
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

load_dotenv()


class JSONFormatter(logging.Formatter):

    def format(self, record):

        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }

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

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


logger = logging.getLogger("ai_application")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:

    console_handler = logging.StreamHandler()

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


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)


search_tool = TavilySearch(
    max_results=2,
    topic="general"
)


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


def process_request(user_id, question):

    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()

    logger.info(
        "AI request received",
        extra={
            "request_id": request_id,
            "user_id": user_id,
            "model": "openai/gpt-oss-120b"
        }
    )

    try:

        result = agent.invoke({
            "messages": [
                {"role": "user", "content": question} # 22-12=20s
            ]
        })

        answer = result["messages"][-1].content
        end_time = time.perf_counter()
        latency_ms = round(
            (end_time - start_time) * 1000,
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

        logger.exception(
            "AI request failed",
            extra={
                "request_id": request_id,
                "user_id": user_id
            }
        )

        raise


if __name__ == "__main__":

    logger.info("AI application started")

    try:

        question = input("\nAsk your AI research assistant: ")

        response = process_request(
            user_id="user_2212",
            question=question
        )

        print("\nAI Response:")
        print(response)

    except Exception as error:
        print(f"\nRequest failed: {error}")

    finally:
        logger.info("AI application stopped")
