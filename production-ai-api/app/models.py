from pydantic import BaseModel, Field
from datetime import datetime,timezone
class ChatRequest(BaseModel):
    """
    Represents a request for a chat message.
    """
    message: str = Field(..., description="The message to be sent in the chat.",min_length=1, max_length=1000)
    thread_id: str | None = Field(default=None, description="The ID of the thread to which the message belongs.")

class ChatResponse(BaseModel):
    response: str 
    thread_id: str | None 
    model_used: str
    cached: bool
    processing_time_ms: float
    timestamp: datetime

class HealthResponse(BaseModel):
    """Application health response."""

    status: str
    environment: str
    version: str
    checks: dict[str, str]

class MetricsResponse(BaseModel):
    """Aggregated application metrics."""

    total_requests: int
    total_errors: int
    error_rate: str
    avg_latency_ms: float
    cache_hit_rate: str
    total_input_tokens: int
    total_output_tokens: int