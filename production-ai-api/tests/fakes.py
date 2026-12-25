class FakeRateLimitRedis:

    def __init__(self):
        self.counts = {}

    async def eval(self, script, numkeys, key, window_seconds):
        self.counts[key] = self.counts.get(key, 0) + 1
        return [self.counts[key], window_seconds]  # [current_count, ttl

class FakeLockRedis:

    def __init__(self):
        self.locks = {}

    async def set(self, key, value, nx=False, ex=None):
        if nx and key in self.locks:
            return None  # someone else holds the lock
        self.locks[key] = value
        return True

    async def eval(self, script, numkeys, key, token):
        if self.locks.get(key) == token:
            del self.locks[key]
            return 1
        return 0

class FakeCache:
    """A dictionary pretending to be the semantic cache."""

    def __init__(self):
        self.store = {}

    def make_key(self, query, context):
        return query

    async def get(self, query, context):
        return self.store.get(query)

    async def set(self, query, response, context):
        self.store[query] = response

class FakeEmbeddingModel:
    """Replaces GoogleGenerativeAIEmbeddings without network calls."""

    def __init__(self, vector=None, error=None):
        self.vector = vector or [0.1, 0.2, 0.3]
        self.error = error
        self.query_calls = []
        self.document_calls = []

    async def aembed_query(self, text):
        if self.error:
            raise self.error
        self.query_calls.append(text)
        return self.vector

    async def aembed_documents(self, texts):
        if self.error:
            raise self.error
        self.document_calls.extend(texts)
        return [self.vector for _ in texts]


class FakeSemanticCollection:
    """In-memory stand-in for the Chroma collection used by SemanticCache."""

    def __init__(self, distance=0.0, error=None):
        self.distance = distance
        self.error = error
        self.records = {}
        self.added = []
        self.deleted = []
        self.queries = []

    async def add(self, ids, embeddings, metadatas):
        if self.error:
            raise self.error
        self.added.append({"ids": ids, "embeddings": embeddings, "metadatas": metadatas})
        for record_id, embedding, metadata in zip(ids, embeddings, metadatas):
            self.records[record_id] = {"embedding": embedding, "metadata": metadata}

    async def query(self, query_embeddings, n_results=1, where=None, include=None):
        if self.error:
            raise self.error
        self.queries.append({
            "query_embeddings": query_embeddings,
            "n_results": n_results,
            "where": where,
            "include": include,
        })
        matches = [
            (record_id, record)
            for record_id, record in self.records.items()
            if where is None
            or record["metadata"].get("context_hash") == where.get("context_hash")
        ][:n_results]
        return {
            "ids": [[record_id for record_id, _ in matches]],
            "distances": [[self.distance for _ in matches]],
            "metadatas": [[record["metadata"] for _, record in matches]],
        }

    async def delete(self, ids):
        self.deleted.append(ids)
        for record_id in ids:
            self.records.pop(record_id, None)

    async def get(self, include=None):
        return {
            "ids": list(self.records),
            "metadatas": [record["metadata"] for record in self.records.values()],
        }

    async def count(self):
        return len(self.records)


class FakeCacheRedis:
    """Async Redis double shared by SemanticCache and RedisStampedeProtection."""

    def __init__(self):
        self.store = {}
        self.ttls = {}
        self.locks = {}
        self.deleted = []

    async def get(self, key):
        return self.store.get(key)

    async def set(self, key, value, ex=None, nx=False):
        if nx:
            if key in self.locks:
                return None
            self.locks[key] = value
            return True
        self.store[key] = value
        self.ttls[key] = ex
        return True

    async def delete(self, key):
        self.deleted.append(key)
        return 1 if self.store.pop(key, None) is not None else 0

    async def exists(self, key):
        return 1 if key in self.store else 0

    async def eval(self, script, numkeys, key, token):
        if self.locks.get(key) == token:
            del self.locks[key]
            return 1
        return 0


class FakeAgent:
    """Replaces ProductionAgent in API tests. It just echoes the message back."""

    async def ainvoke(self, message: str) -> dict:
        return {
            "response": f"Answer to: {message}",
            "model_used": "primary",
            "error": None,
            "try_count": 1,
            "input_tokens": 10,
            "output_tokens": 20,
        }

class FakeProtection:
    async def get_or_compute(self, query, context, generate):
        return await generate(), False