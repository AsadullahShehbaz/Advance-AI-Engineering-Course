import json
import logging
import time
from datetime import datetime, timezone
from prometheus_client import Counter, Histogram

class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }

        extra_data = getattr(
            record,
            "extra_data",
            {}
        )

        if isinstance(extra_data, dict):
            log_data.update(extra_data)

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


def get_logger(name: str = "production_api"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)

    return logger

# Total API requests, separated by outcome.
REQUESTS = Counter(
    "api_requests_total",
    "Total number of API requests",
    ["status"],
)

# Request processing duration in seconds.
REQUEST_LATENCY = Histogram(
    "api_request_duration_seconds",
    "API request processing duration",
)

# Cache hits and misses.
CACHE_EVENTS = Counter(
    "api_cache_events_total",
    "Total cache hits and misses",
    ["result"],
)

# Token usage.
INPUT_TOKENS = Counter(
    "api_input_tokens_total",
    "Total input tokens",
)

OUTPUT_TOKENS = Counter(
    "api_output_tokens_total",
    "Total output tokens",
)


class MetricsCollector:
    def __init__(self):
        self.requests_total = 0
        self.errors_total = 0
        self.latency_sum = 0.0
        self.latency_count = 0
        self.tokens_input = 0
        self.tokens_output = 0
        self.cache_hits = 0
        self.cache_misses = 0

    def record_request(
        self,
        latency_ms: float,
        success: bool = True,
        input_tokens: int = 0,
        output_tokens: int = 0,
        cache_hit: bool = False,
    ):
        self.requests_total += 1

        if not success:
            self.errors_total += 1

        self.latency_sum += latency_ms
        self.latency_count += 1

        self.tokens_input += input_tokens
        self.tokens_output += output_tokens

        if cache_hit:
            self.cache_hits += 1
        else:
            self.cache_misses += 1

        # Update Prometheus metrics.
        REQUESTS.labels(
            status="success" if success else "error"
        ).inc()
        REQUEST_LATENCY.observe(latency_ms / 1000)

        CACHE_EVENTS.labels(result="hit" if cache_hit else "miss").inc()
        INPUT_TOKENS.inc(input_tokens)
        OUTPUT_TOKENS.inc(output_tokens)


    def get_summary(self) -> dict:
        avg_latency = (
            self.latency_sum / self.latency_count # 22+22+22=66/3=22
            if self.latency_count > 0
            else 0.0
        )

        error_rate = (
            (self.errors_total / self.requests_total) * 100 # 12/100
            if self.requests_total > 0
            else 0.0
        )

        cache_total = self.cache_hits + self.cache_misses

        cache_hit_rate = (
            (self.cache_hits / cache_total) * 100 # 22/100
            if cache_total > 0
            else 0.0
        )

        return {
            "total_requests": self.requests_total,
            "total_errors": self.errors_total,
            "error_rate": round(error_rate, 2),
            "avg_latency_ms": round(avg_latency, 2),
            "cache_hit_rate": round(cache_hit_rate, 2),
            "total_input_tokens": self.tokens_input,
            "total_output_tokens": self.tokens_output,
        }

class RequestTimer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.elapsed_ms = (
            time.perf_counter() - self.start
        ) * 1000
