import env_setup  # noqa: F401  (must stay first)

import asyncio
from unittest.mock import AsyncMock, Mock, patch

from app.config import Settings, get_settings
from app.lock import RedisStampedeProtection
from app.semantic_cache import SemanticCache
from fakes import FakeCacheRedis, FakeEmbeddingModel, FakeSemanticCollection

settings = get_settings()


def make_cache(collection=None, model=None, redis=None) -> SemanticCache:
    cache = SemanticCache(redis or FakeCacheRedis())
    cache.model = model or FakeEmbeddingModel()
    cache.collection = collection or FakeSemanticCollection()
    return cache


def test_cache_get_uses_query_embedding_and_returns_cached_response():
    redis = FakeCacheRedis()
    model = FakeEmbeddingModel()
    collection = FakeSemanticCollection()
    cache = make_cache(collection=collection, model=model, redis=redis)
    context = {"model": "primary"}

    asyncio.run(cache.set("  What   IS Docker? ", "Docker is a container tool.", context))
    result = asyncio.run(cache.get("What is Docker?", context))

    assert result == "Docker is a container tool."
    assert model.document_calls == ["what is docker?"]
    assert model.query_calls == ["what is docker?"]
    assert collection.queries[0]["query_embeddings"] == [[0.1, 0.2, 0.3]]
    assert collection.queries[0]["where"] == {"context_hash": cache._context_hash(context)}


def test_cache_miss_when_similarity_below_threshold():
    redis = FakeCacheRedis()
    far_distance = 1 - (settings.SEMANTIC_CACHE_THRESHOLD - 0.1)
    collection = FakeSemanticCollection(distance=far_distance)
    cache = make_cache(collection=collection, redis=redis)
    context = {"model": "primary"}

    asyncio.run(cache.set("What is Docker?", "Docker is a container tool.", context))

    assert asyncio.run(cache.get("What is Docker?", context)) is None


def test_cache_miss_when_collection_is_empty():
    cache = make_cache()

    assert asyncio.run(cache.get("What is Docker?", {})) is None


def test_cache_removes_stale_vector_when_redis_entry_expired():
    redis = FakeCacheRedis()
    collection = FakeSemanticCollection()
    cache = make_cache(collection=collection, redis=redis)
    context = {"model": "primary"}

    asyncio.run(cache.set("What is Docker?", "Docker is a container tool.", context))
    record_id = next(iter(collection.records))
    response_key = collection.records[record_id]["metadata"]["response_key"]
    redis.store.pop(response_key)

    assert asyncio.run(cache.get("What is Docker?", context)) is None
    assert record_id not in collection.records
    assert [record_id] in collection.deleted


def test_cache_get_returns_miss_when_embedding_fails():
    model = FakeEmbeddingModel(error=RuntimeError("google down"))
    cache = make_cache(model=model)

    assert asyncio.run(cache.get("What is Docker?", {})) is None


def test_cache_get_returns_miss_when_chroma_query_fails():
    collection = FakeSemanticCollection(error=RuntimeError("chroma down"))
    cache = make_cache(collection=collection)

    assert asyncio.run(cache.get("What is Docker?", {})) is None


def test_cache_set_stores_document_embedding_context_and_ttl():
    redis = FakeCacheRedis()
    model = FakeEmbeddingModel()
    collection = FakeSemanticCollection()
    cache = make_cache(collection=collection, model=model, redis=redis)
    context = {"model": "primary"}

    asyncio.run(cache.set("  What   IS Docker? ", "Docker is a container tool.", context))

    assert model.document_calls == ["what is docker?"]
    assert model.query_calls == []
    assert len(collection.added) == 1

    record = collection.added[0]
    metadata = record["metadatas"][0]

    assert record["embeddings"] == [[0.1, 0.2, 0.3]]
    assert metadata["context_hash"] == cache._context_hash(context)
    assert metadata["response_key"].startswith("semantic-response:")
    assert redis.store[metadata["response_key"]] == "Docker is a container tool."
    assert redis.ttls[metadata["response_key"]] == settings.CACHE_TTL_SECONDS


def test_cache_set_skips_vector_and_removes_redis_key_when_embedding_fails():
    redis = FakeCacheRedis()
    model = FakeEmbeddingModel(error=RuntimeError("google rate limited"))
    collection = FakeSemanticCollection()
    cache = make_cache(collection=collection, model=model, redis=redis)

    asyncio.run(cache.set("What is Docker?", "Docker is a container tool.", {}))

    assert collection.added == []
    assert redis.store == {}
    assert len(redis.deleted) == 1
    assert redis.deleted[0].startswith("semantic-response:")


def test_cache_set_skips_vector_and_removes_redis_key_when_chroma_add_fails():
    redis = FakeCacheRedis()
    collection = FakeSemanticCollection(error=RuntimeError("chroma down"))
    cache = make_cache(collection=collection, redis=redis)

    asyncio.run(cache.set("What is Docker?", "Docker is a container tool.", {}))

    assert redis.store == {}
    assert len(redis.deleted) == 1
    assert redis.deleted[0].startswith("semantic-response:")


def test_create_wires_gemini_embeddings_and_new_collection_name():
    redis = FakeCacheRedis()
    collection = FakeSemanticCollection()
    chroma_client = Mock()
    chroma_client.get_or_create_collection = AsyncMock(return_value=collection)

    with patch("app.semantic_cache.GoogleGenerativeAIEmbeddings") as embed_cls, patch(
        "app.semantic_cache.chromadb.AsyncHttpClient",
        new=AsyncMock(return_value=chroma_client),
    ):
        cache = asyncio.run(SemanticCache.create(redis))

    embed_cls.assert_called_once_with(
        model=settings.EMBEDDING_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        output_dimensionality=settings.EMBEDDING_DIMENSIONS,
    )
    chroma_client.get_or_create_collection.assert_awaited_once_with(
        name="ai_response_cache_gemini_001_768",
        metadata={"hnsw:space": "cosine"},
    )
    assert cache.model is embed_cls.return_value
    assert cache.collection is collection


def test_config_defaults_for_gemini_embeddings():
    assert Settings.model_fields["EMBEDDING_MODEL"].default == "gemini-embedding-001"
    assert Settings.model_fields["EMBEDDING_DIMENSIONS"].default == 768
    assert (
        Settings.model_fields["SEMANTIC_CACHE_COLLECTION"].default
        == "ai_response_cache_gemini_001_768"
    )


def test_stampede_protection_with_real_cache_generates_once():
    redis = FakeCacheRedis()
    cache = make_cache(redis=redis)
    protection = RedisStampedeProtection(redis, cache)
    calls = {"count": 0}

    async def generate():
        calls["count"] += 1
        return "Docker is a container tool."

    async def run():
        first = await protection.get_or_compute(
            "What is Docker?", {"model": "primary"}, generate
        )
        second = await protection.get_or_compute(
            "What is Docker?", {"model": "primary"}, generate
        )
        return first, second

    first, second = asyncio.run(run())

    assert first == ("Docker is a container tool.", False)
    assert second == ("Docker is a container tool.", True)
    assert calls["count"] == 1


if __name__ == "__main__":
    for name, func in list(globals().items()):
        if name.startswith("test_") and callable(func):
            func()
            print(f"PASSED: {name}")

    print("\nAll semantic cache tests passed!")
