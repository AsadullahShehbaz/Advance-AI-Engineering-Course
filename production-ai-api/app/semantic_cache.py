import hashlib
import json
import uuid
import chromadb
from redis.asyncio import Redis  # async client
from langchain_google_genai import GoogleGenerativeAIEmbeddings

from app.config import get_settings
from app.monitoring import get_logger

settings = get_settings()
logger = get_logger()


class SemanticCache:
    """Cache LLM responses using semantic similarity (fully async)."""

    def __init__(self, redis_client: Redis):
        # Plain __init__: only stores things. Async setup lives in create().
        self.redis = redis_client
        self.model = None
        self.collection = None

    @classmethod
    async def create(cls, redis_client: Redis) -> "SemanticCache":
        self = cls(redis_client)

        self.model = GoogleGenerativeAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            output_dimensionality=settings.EMBEDDING_DIMENSIONS,
            task_type=settings.EMBEDDING_TASK_TYPE
        )

        client = await chromadb.AsyncHttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
        self.collection = await client.get_or_create_collection(
            name=settings.SEMANTIC_CACHE_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
        return self

    @staticmethod
    def _normalize(query: str) -> str:
        return " ".join(query.lower().split())

    @staticmethod
    def _hash(text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()

    def _context_hash(self, context: dict) -> str:
        return self._hash(json.dumps(context, sort_keys=True))

    async def _embed_query(self, query: str) -> list[float]:
        return await self.model.aembed_query(self._normalize(query)) 
    
    async def _embed_document(self, query: str) -> list[float]:
        return (await self.model.aembed_documents([self._normalize(query)]))[0]
    
    def make_key(self, query: str, context: dict) -> str:
        raw = f"{self._normalize(query)}:{self._context_hash(context)}"
        return f"semantic-lock:{self._hash(raw)}"

    async def get(self, query: str, context: dict) -> str | None:
        try:
            embedding = await self._embed_query(query)

            results = await self.collection.query(
                query_embeddings=[embedding],
                n_results=1,
                where={"context_hash": self._context_hash(context)},
                include=["distances", "metadatas"],
            )

            if not results["ids"][0]:
                return None

            similarity = 1 - results["distances"][0][0]
            if similarity < settings.SEMANTIC_CACHE_THRESHOLD:
                return None

            response_key = results["metadatas"][0][0]["response_key"]

            response = await self.redis.get(response_key)
            if response is None:
                # Redis entry expired: remove the stale vector.
                await self.collection.delete(ids=[results["ids"][0][0]])

            return response
        except Exception as error:
            logger.warning(
                "Semantic cache lookup failed; treating as a miss",
                extra={"extra_data": {"error": str(error)}},
            )
            return None

    async def set(self, query: str, response: str, context: dict) -> None:
        record_id = str(uuid.uuid4())
        response_key = f"semantic-response:{record_id}"

        await self.redis.set(
            response_key, response, ex=settings.CACHE_TTL_SECONDS
        )

        try:
            embedding = await self._embed_document(query)
            await self.collection.add(
                ids=[record_id],
                embeddings=[embedding],
                metadatas=[{
                    "context_hash": self._context_hash(context),
                    "response_key": response_key,
                }],
            )
        except Exception as error:
            logger.warning(
                "Semantic cache store failed; skipping vector",
                extra={"extra_data": {"error": str(error)}},
            )
            await self.redis.delete(response_key)

    async def cleanup_expired(self) -> int:
        data = await self.collection.get(include=["metadatas"])

        stale_ids = []
        for record_id, meta in zip(data["ids"], data["metadatas"]):
            if not await self.redis.exists(meta["response_key"]):
                stale_ids.append(record_id)

        if stale_ids:
            await self.collection.delete(ids=stale_ids)

        return len(stale_ids)
