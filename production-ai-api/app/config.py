from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GROQ_API_KEY: str
    GOOGLE_API_KEY: str
    PRIMARY_MODEL: str = "openai/gpt-oss-120b"
    FALLBACK_MODEL: str = "openai/gpt-oss-20b"

    LANGSMITH_TRACING: bool = True
    LANGSMITH_API_KEY: str
    LANGSMITH_AGENT_ID: str = "research-agent"
    LANGSMITH_AGENT_ENVIRONMENT: str = "local"

    APP_ENV: str = "development"
    LOG_LEVEL: str = "INFO"
    RATE_LIMIT_PER_MINUTE: int = 20
    CACHE_TTL_SECONDS: int = 300
    AGENT_MAX_RETRIES: int = 3

    REDIS_URL: str
    RATE_LIMIT_REQUESTS: int = 5
    RATE_LIMIT_WINDOW: int = 30
    SEMANTIC_CACHE_ENABLED: bool = True
    SEMANTIC_CACHE_THRESHOLD: float = 0.85
    SEMANTIC_CACHE_COLLECTION: str = "ai_response_cache_gemini_001_768"
    CHROMA_HOST: str = "localhost"
    CHROMA_PORT: int = 8001

    EMBEDDING_MODEL: str = "gemini-embedding-001"
    EMBEDDING_DIMENSIONS: int = 768
    EMBEDDING_TASK_TYPE: str = "SEMANTIC_SIMILARITY"


    # Must stay lowercase: Pydantic looks for this exact name
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"


@lru_cache()
def get_settings() -> Settings:
    return Settings()