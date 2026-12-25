import time
from app.cache import ResponseCache

cache = ResponseCache(ttl_seconds=3)

query = "What is my account balance?"
user_a = {"user_id": "user-101", "tenant_id": "company-1"}
user_b = {"user_id": "user-202", "tenant_id": "company-1"}

import json, hashlib

history = [
    {"role": "user", "content": "What is RAG?"},
    {"role": "assistant", "content": "RAG combines retrieval with generation."},
]

history_hash = hashlib.sha256(
    json.dumps(history, sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()

# context["conversation_history_hash"] = history_hash

def test_keys_differ_per_user():
    assert cache.make_key(query, user_a) != cache.make_key(query, user_b)

def test_miss_then_hit():
    assert cache.get(query, user_a) is None          # miss
    cache.set(query, "Your balance is $500", user_a)
    assert cache.get(query, user_a) == "Your balance is $500"  # hit

def test_user_b_cannot_see_user_a_answer():
    cache.set(query, "Your balance is $500", user_a)
    assert cache.get(query, user_b) is None