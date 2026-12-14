
import json
import logging
import time
import uuid

from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain_core.callbacks import BaseCallbackHandler

load_dotenv()


# ============================================================
# 1. STRUCTURED JSON LOGGING
# ============================================================

class JSONFormatter(logging.Formatter):
    """Convert log records into structured JSON."""

    def format(self, record):

        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }

        # Include additional information passed through logger.extra
        for field in [
            "request_id",
            "user_id",
            "model",
            "tool",
            "latency_ms",
            "input_tokens",
            "output_tokens"
        ]:
            value = getattr(record, field, None)

            if value is not None:
                log_data[field] = value

        # Include full traceback when an exception occurs
        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data, default=str)


# Configure application logger
logger = logging.getLogger("ai_application")
logger.setLevel(logging.INFO)
logger.propagate = False

# Avoid adding duplicate handlers
if not logger.handlers:

    # Display logs in terminal
    console_handler = logging.StreamHandler()

    # Save logs in a rotating file
    file_handler = RotatingFileHandler(
        "ai_app.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = JSONFormatter()

    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)


# ============================================================
# 2. LANGCHAIN CALLBACK HANDLER
# ============================================================

class AILoggingCallback(BaseCallbackHandler):
    """Log actual LLM and tool execution events."""

    def __init__(self, request_id, user_id):
        self.request_id = request_id
        self.user_id = user_id

    def on_llm_start(self, serialized, prompts, **kwargs):
        logger.info(
            "LLM execution started",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id,
                "model": "openai/gpt-oss-120b"
            }
        )

    def on_llm_end(self, response, **kwargs):

        # Token usage may not be available from every provider.
        usage = response.llm_output or {}
        token_usage = usage.get("token_usage", {})

        logger.info(
            "LLM execution completed",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id,
                "model": "openai/gpt-oss-120b",
                "input_tokens": token_usage.get("prompt_tokens"),
                "output_tokens": token_usage.get("completion_tokens")
            }
        )

    def on_llm_error(self, error, **kwargs):
        logger.error(
            f"LLM execution failed: {error}",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id
            }
        )

    def on_tool_start(self, serialized, input_str, **kwargs):

        tool_name = serialized.get("name", "unknown")

        logger.info(
            "Tool execution started",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id,
                "tool": tool_name
            }
        )

    def on_tool_end(self, output, **kwargs):
        logger.info(
            "Tool execution completed",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id
            }
        )

    def on_tool_error(self, error, **kwargs):
        logger.error(
            f"Tool execution failed: {error}",
            extra={
                "request_id": self.request_id,
                "user_id": self.user_id
            }
        )


# ============================================================
# 3. INITIALIZE THE LLM
# ============================================================

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)


# ============================================================
# 4. INITIALIZE TAVILY SEARCH TOOL
# ============================================================

search_tool = TavilySearch(
    max_results=3,
    topic="general"
)


# ============================================================
# 5. CREATE THE LANGCHAIN AGENT
# ============================================================

agent = create_agent(
    model=llm,
    tools=[search_tool],
    system_prompt="""
    You are a helpful AI research assistant.

    Use the Tavily search tool whenever the user asks
    about recent information, current events, or facts
    that require internet research.

    If web search is unnecessary, answer directly.

    Provide clear and accurate answers.
    """
)


# ============================================================
# 6. PROCESS USER REQUEST WITH LOGGING
# ============================================================

def process_request(user_id, question):

    # Generate a unique ID for this request
    request_id = str(uuid.uuid4())

    # Measure total execution time
    start_time = time.perf_counter()

    # Create callback handler for this request
    callback = AILoggingCallback(
        request_id=request_id,
        user_id=user_id
    )

    logger.info(
        "AI request received",
        extra={
            "request_id": request_id,
            "user_id": user_id,
            "model": "openai/gpt-oss-120b"
        }
    )

    try:

        # Execute the real LangChain agent
        result = agent.invoke(
            {
                "messages": [
                    {"role": "user", "content": question}
                ]
            },
            config={
                "callbacks": [callback]
            }
        )

        # Extract the final AI response
        answer = result["messages"][-1].content

        # Calculate total request latency
        latency_ms = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        logger.info(
            "AI request completed successfully",
            extra={
                "request_id": request_id,
                "user_id": user_id,
                "model": "openai/gpt-oss-120b",
                "latency_ms": latency_ms
            }
        )

        return answer

    except Exception:

        # Log the complete exception traceback
        logger.exception(
            "AI request failed",
            extra={
                "request_id": request_id,
                "user_id": user_id
            }
        )

        raise


# ============================================================
# 7. RUN THE APPLICATION
# ============================================================

if __name__ == "__main__":

    logger.info("AI application started")

    try:

        question = input("\nAsk your AI research assistant: ")

        response = process_request(
            user_id="user_123",
            question=question
        )

        print("\nAI Response:")
        print(response)

    except Exception as error:
        print(f"\nRequest failed: {error}")

    finally:
        logger.info("AI application stopped")
