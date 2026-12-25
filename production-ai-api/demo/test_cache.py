# check_cache.py
import os
from dotenv import load_dotenv
load_dotenv()

import chromadb
from redis import Redis
from app.config import get_settings

s = get_settings()
r = Redis.from_url(s.REDIS_URL, decode_responses=True)

keys = r.keys("semantic-response:*")
print("Redis entries:", len(keys))
for k in keys[:5]:
    print(" ", k, "TTL left (s):", r.ttl(k))

col = chromadb.PersistentClient(path=s.SEMANTIC_CACHE_PATH).get_or_create_collection(
    s.SEMANTIC_CACHE_COLLECTION
)
print("Chroma vectors:", col.count())
print("Chroma path:", os.path.abspath(s.SEMANTIC_CACHE_PATH))