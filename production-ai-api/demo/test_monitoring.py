import time

from app.monitoring import (
    get_logger,
    MetricsCollector,
    RequestTimer,
)

logger = get_logger()
metrics = MetricsCollector()

logger.info(
    "Application started",
    extra={
        "extra_data": {
            "environment": "development",
        }
    }
)

with RequestTimer() as timer:
    time.sleep(0.1)

metrics.record_request(
    latency_ms=timer.elapsed_ms,
    success=True,
    input_tokens=100,
    output_tokens=250,
    cache_hit=False,
)

with RequestTimer() as timer:
    time.sleep(0.02)

metrics.record_request(
    latency_ms=timer.elapsed_ms,
    success=True,
    cache_hit=True,
)

with RequestTimer() as timer:
    time.sleep(0.05)

metrics.record_request(
    latency_ms=timer.elapsed_ms,
    success=False,
)

logger.error(
    "Request failed",
    extra={
        "extra_data": {
            "request_id": "req-3",
        }
    }
)

print(metrics.get_summary())