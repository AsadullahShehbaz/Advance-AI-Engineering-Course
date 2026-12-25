import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from langsmith import traceable
from redis.asyncio import Redis as AsyncRedis
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response


from app.agent import ProductionAgent
from app.config import get_settings
from app.lock import RedisStampedeProtection
from app.models import ChatRequest, ChatResponse, HealthResponse, MetricsResponse
from app.monitoring import MetricsCollector, get_logger
from app.rate_limiter import RateLimiter
from app.security import SecurityPipeline
from app.semantic_cache import SemanticCache


load_dotenv()

settings = get_settings()
logger = get_logger()

class SecureChatResponse(ChatResponse):
    """ChatResponse plus the notes from the security layer."""

    security_notes: list[str] = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Production AI API")

    async_redis = AsyncRedis.from_url(settings.REDIS_URL, decode_responses=True)

    app.state.security = SecurityPipeline()
    app.state.cache = await SemanticCache.create(async_redis)
    removed = await app.state.cache.cleanup_expired() 
    logger.info(                                               
        "Removed expired cache vectors",                       
        extra={"extra_data": {"removed": removed}},
    )                                                          
    app.state.protection = RedisStampedeProtection(async_redis, app.state.cache)
    app.state.metrics = MetricsCollector()
    app.state.agent = ProductionAgent()
    app.state.rate_limiter = RateLimiter(
        async_redis,
        max_requests=settings.RATE_LIMIT_REQUESTS,
        window_seconds=settings.RATE_LIMIT_WINDOW,
    )

    logger.info("Production AI API started successfully")
    yield

    logger.info("Final metrics", extra={"extra_data": app.state.metrics.get_summary()})
    await async_redis.aclose()


app = FastAPI(
    title="Production AI API",
    description="A secure and observable LangGraph-powered AI API",
    version="1.0.0",
    lifespan=lifespan,
)

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path in {
        "/health",
        "/metrics",
        "/metrics/prometheus",
    }:
        return await call_next(request)


    client_ip = request.client.host if request.client else "unknown"
    result = await request.app.state.rate_limiter.is_allowed(client_ip)

    if not result["allowed"]:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Please try again later."},
            headers={"Retry-After": str(result["retry_after"])},
        )

    return await call_next(request)

@traceable(
    name="production_api_chat",
    metadata={"component": "production-ai-api"},
    # Keep the raw message and app objects out of this trace
    process_inputs=lambda inputs: {"thread_id": inputs["request"].thread_id},
)
async def run_chat(request: ChatRequest, state) -> SecureChatResponse:
    """The chat pipeline, traced in LangSmith."""
    start = time.perf_counter()
    request_id = str(uuid.uuid4())
    success = False
    cached = False

    model_used = "cache"
    usage = {"input_tokens": 0, "output_tokens": 0} 

    try:
            # 1. Input security and PII masking
            security = state.security.process_input(request.message)
            if not security["allowed"]:
                raise HTTPException(400, "Your message was blocked by our security filters.")
           
            # Runs only on a cache miss
            async def generate() -> str:
                nonlocal model_used
    
                # 3. LangGraph agent (retries and fallback are inside it)
                result = await state.agent.ainvoke(security["text"])
                if result["error"]:
                    logger.error(
                        "Agent failed",
                        extra={"extra_data": {"request_id": request_id, "error": result["error"]}},
                    )
                    raise HTTPException(502, "The AI service could not process your request.")

                usage.update(                              
                    input_tokens=result["input_tokens"],
                    output_tokens=result["output_tokens"],
                )
               # 4. Output validation (raising here means nothing gets cached)
                output = state.security.process_output(result["response"])
                if output["blocked"]:
                    raise HTTPException(422, "The generated response failed validation.")

                security["warnings"].extend(output["warnings"])
                model_used = result["model_used"]
                return output["text"]

            response, cached = await state.protection.get_or_compute(
                        security["text"], {"model": settings.PRIMARY_MODEL}, generate
                    )
            success = True
    
            return SecureChatResponse(
                response=response,
                thread_id=request.thread_id,
                model_used=model_used,
                cached=cached,
                processing_time_ms=round((time.perf_counter() - start) * 1000, 2),
                timestamp=datetime.now(timezone.utc),
                security_notes=security["warnings"],
            )

    except HTTPException:
        raise
    
    except Exception:
        logger.exception("Chat request failed", extra={"extra_data": {"request_id": request_id}})
        raise HTTPException(500, "An internal error occurred.")

    finally:
        # 6. Record every outcome exactly once
        state.metrics.record_request(
            latency_ms=(time.perf_counter() - start) * 1000,
            success=success,
            cache_hit=cached,
            **usage, 
        )

@app.post("/chat", response_model=SecureChatResponse)
async def chat(request: ChatRequest, http_request: Request):
    return await run_chat(request, http_request.app.state)


@app.get("/health", response_model=HealthResponse)
async def health_check(request: Request):
    state = request.app.state
    checks = {
        name: "ok" if getattr(state, name, None) is not None else "unavailable"
        for name in ("agent", "security", "cache")
    }

    return HealthResponse(
        status="healthy" if all(v == "ok" for v in checks.values()) else "unhealthy",
        environment=settings.APP_ENV,
        version="1.0.0",
        checks=checks,
    )


@app.get("/metrics/prometheus")
def prometheus_metrics():
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.get("/metrics", response_model=MetricsResponse)
async def get_metrics(request: Request):
    summary = request.app.state.metrics.get_summary()
    summary["error_rate"] = f"{summary['error_rate']}%"
    summary["cache_hit_rate"] = f"{summary['cache_hit_rate']}%"
    return summary


@app.get("/cache/stats")
async def cache_stats(request: Request):
    metrics = request.app.state.metrics
    hits = metrics.cache_hits
    misses = metrics.cache_misses - metrics.errors_total  # failed requests aren't misses
    total = hits + misses

    return {
        "hits": hits,
        "misses": misses,
        "hit_rate": round(hits / total, 2) if total else 0.0,
        "cached_entries": await request.app.state.cache.collection.count(),
    }