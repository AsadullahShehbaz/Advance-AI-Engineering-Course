from redis import Redis
from redis.exceptions import RedisError
from dotenv import load_dotenv
import hashlib
import time

import json
import os 

load_dotenv()
class ResponseCache:

    # Cache Memory : { "hashed_query" : ("LLM Response",created_timestamps)}
    def __init__(self, ttl_seconds: int = 300):
        self.ttl_seconds = ttl_seconds
        self.hits = 0
        self.misses = 0

        self.client = Redis.from_url(
            os.getenv("REDIS_URL"),
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
        )
     
    def make_key(self, query: str, context: dict | None = None) -> str:
        normalized_query = query.strip().lower()

        cached_data = {
            "query": normalized_query,
            "context": context or {}
        }

        serialized = json.dumps(
            cached_data,
            sort_keys=True, 
            separators=(",",":"),
            default=str
        )
        key = hashlib.sha256(
            serialized.encode("utf-8")
        ).hexdigest()
        return f"cached_response:{key}"

    def get(self, query: str, context: dict | None = None):
        key = self.make_key(query,context)

        try:
            response = self.client.get(key)
        except RedisError:
            self.misses += 1
            return None

        if response is None:
            self.misses += 1
            return None

        self.hits +=1
        return response 

    def set(self, query: str, response: str,context: dict | None = None):
        key = self.make_key(query,context)

        try:
            self.client.set(
                key,
                response,
                ex=self.ttl_seconds,
            )
        except RedisError:
            # Fail open: skip caching rather than breaking response generation
            pass

    def stats(self) -> dict:
        total = self.hits + self.misses

        hit_rate = (
            (self.hits / total) * 100 # 22 / 100 * 100 = 22%
            if total > 0
            else 0.0
        )

        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": round(hit_rate, 2)
        }