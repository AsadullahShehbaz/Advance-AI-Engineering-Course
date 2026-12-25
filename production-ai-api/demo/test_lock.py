import time
from app.cache import ResponseCache
from concurrent.futures import ThreadPoolExecutor
import threading
import time
import uuid
import pytest

def test_cache_lifecycle():
    cache = ResponseCache(ttl_seconds=3)
    query = "What is Python?"

    # 1. First lookup (cache miss)
    assert cache.get(query) is None

    # 2. Store response
    cache.set(query, "Python is a high-level programming language.")

    # 3. Second lookup (cache hit)
    assert cache.get(query) == "Python is a high-level programming language."

    # 4. Case-insensitive lookup (remove if your cache is case-sensitive)
    assert cache.get("what is python?") == "Python is a high-level programming language."

    # 5. Different query (cache miss)
    assert cache.get("What is JavaScript?") is None

    # 6. Lookup after expiration
    time.sleep(4)
    assert cache.get(query) is None

    # 7. Cache statistics check
    stats = cache.stats()
    assert isinstance(stats, dict)





def test_cache_stampede_protection_single_flight():
    llm_call_count = 0
    counter_lock = threading.Lock()
    test_id = uuid.uuid4().hex
    cache_key = f"redis-question-{test_id}"
    expected_response = "Redis caching explained."
    num_workers = 10

    def fake_llm() -> str:
        nonlocal llm_call_count
        with counter_lock:
            llm_call_count += 1
        # Simulate a slow LLM call so concurrent threads overlap.
        time.sleep(0.2)
        return expected_response

    def make_request() -> str:
        return stampede_protection.get_or_compute(
            query=cache_key,
            context={"model": "test-model"},
            generate_response=fake_llm,
        )

    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        results = list(executor.map(lambda _: make_request(), range(num_workers)))

    assert llm_call_count == 1, f"Expected 1 LLM call, got {llm_call_count}"
    assert len(results) == num_workers
    assert len(set(results)) == 1
    assert all(r == expected_response for r in results)