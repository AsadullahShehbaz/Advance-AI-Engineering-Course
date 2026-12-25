import asyncio
import inspect
import secrets
import random
import time

from redis.asyncio import Redis


class RedisStampedeProtection:
    RELEASE_SCRIPT = """
    if redis.call("GET", KEYS[1]) == ARGV[1] then
        return redis.call("DEL", KEYS[1])
    end
    return 0
    """

    def __init__(self, redis_client: Redis, cache, lock_ttl=60, wait_timeout=30):
        self.redis = redis_client
        self.cache = cache
        self.lock_ttl = lock_ttl
        self.wait_timeout = wait_timeout

    async def get_or_compute(self, query, context, generate_response):
        cached = await self.cache.get(query, context)
        if cached is not None:
            return cached, True

        lock_key = f"cache-lock:{self.cache.make_key(query, context)}"
        token = secrets.token_urlsafe(32)
        deadline = time.monotonic() + self.wait_timeout

        while time.monotonic() < deadline:
            if await self.redis.set(lock_key, token, nx=True, ex=self.lock_ttl):
                try:
                    cached = await self.cache.get(query, context)  # double-check
                    if cached is not None:
                        return cached, True           
                    response = await generate_response()

                    await self.cache.set(query, response, context)
                    return response, False
                finally:
                    await self.redis.eval(self.RELEASE_SCRIPT, 1, lock_key, token)

            await asyncio.sleep(random.uniform(0.05, 0.15))
            cached = await self.cache.get(query, context)
            if cached is not None:
                return cached, True

        raise TimeoutError("Timed out waiting for cached response")