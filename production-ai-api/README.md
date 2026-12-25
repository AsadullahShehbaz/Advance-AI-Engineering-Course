# Production AI API

A production-grade, secure, observable AI chat API powered by **FastAPI**, **LangGraph**, and **Groq**, with semantic caching (ChromaDB + Gemini embeddings), Redis-backed rate limiting and stampede protection, prompt-injection/PII defense, LangSmith tracing, and Prometheus/Grafana monitoring.

## Features

- **LangGraph agent** with automatic retries and a fallback LLM
- **Semantic cache** — similar questions (not just identical ones) are answered from cache using vector similarity
- **Cache stampede protection** — distributed Redis lock so concurrent identical requests trigger only one LLM call
- **Rate limiting** — atomic Redis Lua-scripted sliding window, per client IP
- **Security pipeline**
  - Prompt-injection detection on input
  - PII masking (email, phone, SSN, credit card) on input and output
  - Unsafe-content validation of model output
- **Observability**
  - Structured JSON logs
  - `/metrics` JSON summary and `/metrics/prometheus` Prometheus exposition
  - LangSmith tracing of the chat pipeline and agent
- **Health checks** for the agent, security layer, and cache
- **Docker Compose** stack with Redis, ChromaDB, Prometheus, and Grafana
- **Test suite** — unit, API, agent, semantic cache, live integration, and LLM-as-a-Judge tests

## Architecture

```
                        ┌────────────────────────────────────────────┐
                        │                FastAPI app                 │
                        │                                            │
  Client ──POST /chat──▶│  Rate limiter (Redis)                      │
                        │        │                                   │
                        │        ▼                                   │
                        │  Security pipeline (injection + PII)       │
                        │        │                                   │
                        │        ▼                                   │
                        │  Stampede lock (Redis) ──▶ Semantic cache  │
                        │        │                    (ChromaDB +    │
                        │        │                     Gemini embeds) │
                        │        ▼                                   │
                        │  LangGraph agent                           │
                        │   primary LLM ──retry──▶ fallback LLM      │
                        │        │                                   │
                        │        ▼                                   │
                        │  Output validation ──▶ Metrics + LangSmith │
                        └────────────────────────────────────────────┘
```

Request flow (`POST /chat`):

1. Rate limit check (Redis, atomic Lua script)
2. Input sanitization + prompt-injection detection + PII masking
3. Semantic cache lookup (context-aware, cosine similarity threshold)
4. On miss: acquire Redis lock, re-check cache, then invoke the LangGraph agent
5. Agent tries the primary model up to `AGENT_MAX_RETRIES` times, then falls back to the secondary model
6. Output validation (PII masking + unsafe content blocking)
7. Response stored in the semantic cache, metrics recorded, trace sent to LangSmith

## Tech Stack

| Layer            | Technology                                   |
| ---------------- | -------------------------------------------- |
| API framework    | FastAPI + Uvicorn                            |
| Agent orchestration | LangGraph                                 |
| LLM providers    | Groq (`openai/gpt-oss-120b`, `openai/gpt-oss-20b`) |
| Embeddings       | Google Gemini (`gemini-embedding-001`, 768d) |
| Vector store     | ChromaDB                                     |
| Cache / locks / rate limiting | Redis (async client)           |
| Validation       | Pydantic v2 + pydantic-settings              |
| Tracing          | LangSmith                                    |
| Metrics          | prometheus_client                            |
| Containerization | Docker + Docker Compose                      |
| Testing          | pytest, httpx                                |

## Project Structure

```
.
├── app/
│   ├── main.py            # FastAPI app, /chat pipeline, endpoints, lifespan
│   ├── agent.py           # LangGraph agent (primary → fallback → error node)
│   ├── config.py          # Pydantic settings (env vars)
│   ├── models.py          # Request/response schemas
│   ├── security.py        # Input sanitizer, PII detector, output validator
│   ├── semantic_cache.py  # ChromaDB + Gemini semantic cache
│   ├── lock.py            # Redis stampede protection
│   ├── rate_limiter.py    # Redis fixed-window rate limiter
│   ├── monitoring.py      # JSON logging, metrics collector, Prometheus metrics
│   └── cache.py           # Simple hash-based response cache (standalone utility)
├── tests/
│   ├── test_unit.py           # Security, validation, rate limiter, metrics, cache
│   ├── test_agent.py          # Agent retry / fallback / routing
│   ├── test_api.py            # API behavior with fake services
│   ├── test_semantic_cache.py # Semantic cache + stampede lock
│   ├── test_integration.py    # Live integration suite (needs running server)
│   ├── test_api_judge.py      # LLM-as-a-Judge quality evaluation (needs live server)
│   ├── fakes.py               # In-memory fakes for Redis, Chroma, LLMs
│   ├── env_setup.py           # Fake API keys for tests
│   └── conftest.py
├── monitoring/
│   └── prometheus.yml     # Prometheus scrape config
├── compose.yml            # Full stack: api, redis, chroma, prometheus, grafana
├── Dockerfile             # python:3.14-slim image for the API
├── requirements.txt
├── pytest.ini
└── .env                   # Local secrets (not committed)
```

## Getting Started

### Prerequisites

- Python 3.14 (the Docker image uses `python:3.14-slim`)
- Docker + Docker Compose (for the full stack)
- Redis (local or hosted)
- ChromaDB (local or hosted)
- API keys: **Groq**, **Google AI (Gemini embeddings)**, **LangSmith**

### 1. Environment variables

Create a `.env` file in the project root:

```env
# Required
GROQ_API_KEY=your_groq_api_key
GOOGLE_API_KEY=your_google_api_key
LANGSMITH_API_KEY=your_langsmith_api_key
REDIS_URL=redis://localhost:6379/0

# Models
PRIMARY_MODEL=openai/gpt-oss-120b
FALLBACK_MODEL=openai/gpt-oss-20b

# Agent
AGENT_MAX_RETRIES=3

# Tracing
LANGSMITH_TRACING=true
LANGSMITH_AGENT_ID=research-agent
LANGSMITH_AGENT_ENVIRONMENT=local

# App
APP_ENV=development
LOG_LEVEL=INFO

# Rate limiting
RATE_LIMIT_REQUESTS=5
RATE_LIMIT_WINDOW=30
RATE_LIMIT_PER_MINUTE=20

# Cache
CACHE_TTL_SECONDS=300
SEMANTIC_CACHE_ENABLED=true
SEMANTIC_CACHE_THRESHOLD=0.85
SEMANTIC_CACHE_COLLECTION=ai_response_cache_gemini_001_768

# Chroma
CHROMA_HOST=localhost
CHROMA_PORT=8001

# Embeddings
EMBEDDING_MODEL=gemini-embedding-001
EMBEDDING_DIMENSIONS=768
EMBEDDING_TASK_TYPE=SEMANTIC_SIMILARITY
```

### 2. Run locally

```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Make sure Redis is reachable at `REDIS_URL` and ChromaDB at `CHROMA_HOST:CHROMA_PORT` before starting.

Interactive API docs: http://localhost:8000/docs

### 3. Run with Docker Compose

```bash
docker compose up -d
```

This starts:

| Service    | Port | Notes                                        |
| ---------- | ---- | -------------------------------------------- |
| api        | 8000 | The FastAPI application                      |
| redis      | —    | Internal only, persistent volume             |
| chroma     | —    | Internal only, persistent volume             |
| prometheus | 127.0.0.1:9090 | Only with the `monitoring` profile |
| grafana    | 127.0.0.1:3000 | Only with the `monitoring` profile |

Compose overrides `REDIS_URL`, `CHROMA_HOST`, and `CHROMA_PORT` for the container network, so the values in `.env` are used only for local (non-Docker) runs.

To include Prometheus + Grafana:

```bash
docker compose --profile monitoring up -d
```

To rebuild the API image locally instead of pulling the published image:

```bash
docker build -t asadullahshehbaz/agentic-ai-engineering-course-api:latest .
```

## API Reference

### `POST /chat`

Send a message to the AI agent.

**Request**

```json
{
  "message": "What is Docker?",
  "thread_id": "optional-thread-id"
}
```

- `message`: 1–1000 characters (required)
- `thread_id`: optional client-supplied identifier, echoed back in the response

**Response `200`**

```json
{
  "response": "Docker is a platform for packaging applications into containers.",
  "thread_id": "optional-thread-id",
  "model_used": "primary",
  "cached": false,
  "processing_time_ms": 812.4,
  "timestamp": "2026-01-01T12:00:00Z",
  "security_notes": []
}
```

**Errors**

| Status | Meaning                                                        |
| ------ | -------------------------------------------------------------- |
| 400    | Message blocked by input security filters (prompt injection)   |
| 422    | Invalid request body, or generated response failed validation  |
| 429    | Rate limit exceeded — see the `Retry-After` header             |
| 500    | Internal error                                                 |
| 502    | The AI service could not process the request (both models failed) |

**Example**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is Docker?", "thread_id": "t1"}'
```

### `GET /health`

Returns overall status plus per-component checks (`agent`, `security`, `cache`). Not rate limited.

```json
{
  "status": "healthy",
  "environment": "development",
  "version": "1.0.0",
  "checks": { "agent": "ok", "security": "ok", "cache": "ok" }
}
```

### `GET /metrics`

JSON summary of runtime metrics: total requests, errors, error rate, average latency, cache hit rate, and token usage. Not rate limited.

### `GET /metrics/prometheus`

Prometheus exposition format, scraped by Prometheus at `/metrics/prometheus`. Not rate limited.

Exposed metrics:

- `api_requests_total{status}` — counter
- `api_request_duration_seconds` — histogram
- `api_cache_events_total{result}` — counter (`hit` / `miss`)
- `api_input_tokens_total`, `api_output_tokens_total` — counters

### `GET /cache/stats`

```json
{
  "hits": 10,
  "misses": 4,
  "hit_rate": 0.71,
  "cached_entries": 4
}
```

## How the Semantic Cache Works

1. The input is normalized (lowercased, whitespace-collapsed).
2. A **context hash** (e.g. `{"model": "openai/gpt-oss-120b"}`) scopes the cache so answers are never reused across different contexts.
3. The query is embedded with Gemini (`gemini-embedding-001`, 768 dimensions) and ChromaDB performs a cosine-similarity search restricted to the same context hash.
4. If the best match has similarity ≥ `SEMANTIC_CACHE_THRESHOLD` (default `0.85`), the response is fetched from Redis (`CACHE_TTL_SECONDS`, default `300s`).
5. If the Redis entry has expired, the stale vector is deleted from ChromaDB automatically.
6. Cache failures **fail open** — they are logged as warnings and treated as a miss so the API keeps working.

### Stampede protection

`RedisStampedeProtection` (`app/lock.py`):

- Acquires a distributed lock (`SET NX EX`) keyed by query + context hash.
- Double-checks the cache after acquiring the lock.
- Runs the LLM only once for concurrent identical requests.
- Releases the lock with a compare-and-delete Lua script (safe against lock expiry races).
- Waiters poll the cache and give up after `wait_timeout` (30s) with a `TimeoutError`.

## Security Pipeline

| Stage  | Component          | Behavior                                                        |
| ------ | ------------------ | --------------------------------------------------------------- |
| Input  | `InputSanitizer`   | Blocks prompt-injection patterns (`ignore previous instructions`, `reveal your system prompt`, etc.) → HTTP 400 |
| Input  | `InputSanitizer.clean` | Strips `---`, `===`, `###` delimiters                       |
| Input  | `PIIDetector`      | Masks emails, phone numbers, SSNs, and credit cards before the text reaches the LLM |
| Output | `OutputValidator`  | Masks PII in model output, blocks responses containing unsafe patterns → HTTP 422 |

Security notes (e.g. `"PII detected and masked: email"`) are returned in the `security_notes` field of the response.

## Rate Limiting

- Fixed-window counter per client IP, implemented with an atomic Redis Lua script (`INCR` + `EXPIRE`).
- Defaults: **5 requests per 30 seconds** (`RATE_LIMIT_REQUESTS`, `RATE_LIMIT_WINDOW`).
- Blocked requests return `429` with a `Retry-After` header.
- `/health`, `/metrics`, and `/metrics/prometheus` are exempt.

## Monitoring

- **Structured JSON logs** via `app/monitoring.py` (timestamp, level, message, module, function, plus any `extra_data`).
- **Prometheus** scrapes `api:8000/metrics/prometheus` every 15s (see `monitoring/prometheus.yml`).
- **Grafana** is available at http://127.0.0.1:3000 (default `admin`/`admin`) with a persistent volume — add Prometheus (`http://prometheus:9090`) as a data source.
- **LangSmith** traces the full chat pipeline (`production_api_chat`) and agent invocation (`production_agent_invoke`), with raw message contents excluded from the trace inputs.

## Testing

### Unit and API tests (no network, no real Redis/Chroma/LLM)

```bash
pytest tests/ -v
```

Covers:

- `test_unit.py` — security pipeline, request validation, rate limiter, metrics, cache + stampede lock
- `test_agent.py` — primary success, retry recovery, fallback, total failure, graph routing
- `test_api.py` — health, chat success, injection blocking, PII masking, validation errors, rate limiting, metrics
- `test_semantic_cache.py` — cache hits/misses, threshold behavior, stale vector cleanup, fail-open behavior, lock integration

Tests use fake API keys (`tests/env_setup.py`) and in-memory doubles (`tests/fakes.py`), so they run fully offline.

### Integration suite (requires a running server)

```bash
uvicorn app.main:app --port 8000    # terminal 1
python tests/test_integration.py    # terminal 2
```

Checks health, a real chat answer, cache hits on repeated questions, and rate-limit enforcement (waits 30s for a fresh window).

### LLM-as-a-Judge (requires a running server)

```bash
python tests/test_api_judge.py
```

Sends real questions to `/chat` and grades the answers on correctness, relevance, clarity, and completeness (1–10). An answer passes at an overall score of 7+.

## Configuration Reference

| Variable                   | Default                              | Description                                   |
| -------------------------- | ------------------------------------ | --------------------------------------------- |
| `GROQ_API_KEY`             | — (required)                         | Groq API key                                  |
| `GOOGLE_API_KEY`           | — (required)                         | Google AI key for Gemini embeddings           |
| `LANGSMITH_API_KEY`        | — (required)                         | LangSmith API key                             |
| `REDIS_URL`                | — (required)                         | Redis connection URL                          |
| `PRIMARY_MODEL`            | `openai/gpt-oss-120b`                | Primary Groq model                            |
| `FALLBACK_MODEL`           | `openai/gpt-oss-20b`                 | Fallback Groq model                           |
| `AGENT_MAX_RETRIES`        | `3`                                  | Primary-model attempts before fallback        |
| `LANGSMITH_TRACING`        | `true`                               | Enable LangSmith tracing                      |
| `LANGSMITH_AGENT_ID`       | `research-agent`                     | Agent identifier in traces                    |
| `LANGSMITH_AGENT_ENVIRONMENT` | `local`                           | Environment tag in traces                     |
| `APP_ENV`                  | `development`                        | Environment name (reported by `/health`)      |
| `LOG_LEVEL`                | `INFO`                               | Log level                                     |
| `RATE_LIMIT_REQUESTS`      | `5`                                  | Requests allowed per window                   |
| `RATE_LIMIT_WINDOW`        | `30`                                 | Window length in seconds                      |
| `RATE_LIMIT_PER_MINUTE`    | `20`                                 | Legacy per-minute limit setting               |
| `CACHE_TTL_SECONDS`        | `300`                                | Redis response TTL                            |
| `SEMANTIC_CACHE_ENABLED`   | `true`                               | Enable semantic cache                         |
| `SEMANTIC_CACHE_THRESHOLD` | `0.85`                               | Minimum cosine similarity for a hit           |
| `SEMANTIC_CACHE_COLLECTION`| `ai_response_cache_gemini_001_768`   | ChromaDB collection name                      |
| `CHROMA_HOST`              | `localhost`                          | ChromaDB host                                 |
| `CHROMA_PORT`              | `8001`                               | ChromaDB port (compose uses `8000` internally)|
| `EMBEDDING_MODEL`          | `gemini-embedding-001`               | Gemini embedding model                        |
| `EMBEDDING_DIMENSIONS`     | `768`                                | Embedding vector size                         |
| `EMBEDDING_TASK_TYPE`      | `SEMANTIC_SIMILARITY`                | Gemini embedding task type                    |

## Design Notes

- **Fail-open caching** — Redis/Chroma/embedding failures never take the API down; they degrade to a cache miss.
- **Fail-closed security** — blocked input returns `400`; blocked output returns `422` and is never cached.
- **Exactly-once metrics** — every chat outcome is recorded once in a `finally` block, including failures.
- **Trace hygiene** — LangSmith `process_inputs` strips raw messages, tracing only `thread_id`.
- **Versioned cache namespace** — the collection name encodes the embedding model and dimensions (`gemini_001_768`) so switching embedding models never mixes incompatible vectors.
