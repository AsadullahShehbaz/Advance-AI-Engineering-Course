from redis.asyncio import Redis

class RateLimiter:
    def __init__(self,redis_client: Redis,max_requests: int=20,window_seconds: int=60):
        self.redis = redis_client
        self.max_requests= max_requests
        self.window_seconds = window_seconds

        self.script = """
        local current = redis.call("INCR", KEYS[1])
        if current == 1 then
            redis.call("EXPIRE", KEYS[1], ARGV[1])
        end

        local ttl = redis.call("TTL",KEYS[1])
        return {current, ttl}
        """

    async def is_allowed(self, client_id: str) -> dict:

        # Create a unique Redis key for this client.
        key = f"rate_limit:{client_id}"

        result = await self.redis.eval(
            self.script,
            1,
            key,
            self.window_seconds,
        )

        request_count = int(result[0])
        remaining_time = int(result[1])
        remaining_requests = self.max_requests - request_count # 20-12

        allowed = request_count <= self.max_requests
        return {
            "allowed": allowed,
            "limit": self.max_requests,
            "remaining": remaining_requests,
            "retry_after": max(0, remaining_time),
        }