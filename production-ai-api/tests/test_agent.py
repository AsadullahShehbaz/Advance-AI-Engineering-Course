import env_setup  # noqa: F401 (must stay first)

import asyncio
from unittest.mock import AsyncMock, Mock

from langchain_core.messages import AIMessage

from app.agent import ProductionAgent

def make_agent(primary=None, fallback=None) -> ProductionAgent:
    """Build the real agent, then swap its two LLMs for mocks."""

    agent = ProductionAgent()

    # Replace the primary LLM
    agent.primary_llm = Mock()
    agent.primary_llm.ainvoke = primary or AsyncMock()

    # Replace the fallback LLM
    agent.fallback_llm = Mock()
    agent.fallback_llm.ainvoke = fallback or AsyncMock()

    return agent

def good_answer(text: str) -> AsyncMock:
    """A mock LLM that always answers with text."""

    return AsyncMock(
        return_value=AIMessage(
            content=text,
            usage_metadata={
                "input_tokens": 5,
                "output_tokens": 1,
                "total_tokens": 6
            }
        )
    )

mock_llm = good_answer("Paris")

def broken_llm() -> AsyncMock:
    """Simulate an LLM provider failure."""

    return AsyncMock(
        side_effect=Exception("Groq is down")
    )

def test_primary_model_success():

    agent = make_agent(
        primary=good_answer("Paris")
    )

    result = asyncio.run(
        agent.ainvoke("What is the capital of France?")
    )

    assert result["response"] == "Paris"
    assert result["model_used"] == "primary"
    assert result["error"] is None
    assert result["input_tokens"] == 5

    agent.fallback_llm.ainvoke.assert_not_called()

def test_fallback_when_primary_fails():

    agent = make_agent(
        primary=broken_llm(),
        fallback=good_answer("Paris (fallback)")
    )

    result = asyncio.run(
        agent.ainvoke("What is the capital of France?")
    )

    assert result["response"] == "Paris (fallback)"
    assert result["model_used"] == "fallback"
    assert result["error"] is None

    assert agent.primary_llm.ainvoke.call_count == agent.max_tries

def test_both_models_fail():

    agent = make_agent(
        primary=broken_llm(),
        fallback=broken_llm()
    )

    result = asyncio.run(
        agent.ainvoke("Hello")
    )

    assert "unable to process" in result["response"].lower()
    assert result["error"] is not None
    assert result["model_used"] is None

def test_retry_recovers():

    flaky = AsyncMock(
        side_effect=[
            Exception("temporary error"),
            AIMessage(content="Hello!")
        ]
    )

    agent = make_agent(primary=flaky)

    result = asyncio.run(
        agent.ainvoke("Hi")
    )

    assert result["response"] == "Hello!"
    assert result["model_used"] == "primary"
    assert result["try_count"] == 2

    agent.fallback_llm.ainvoke.assert_not_called()

def test_routing():

    agent = make_agent()

    assert agent.route_after_process(
        {"error": "boom"}
    ) == "fallback"

    assert agent.route_after_process(
        {"error": None}
    ) == "__end__"

    assert agent.route_after_fallback(
        {"error": "boom"}
    ) == "handle_error"

    assert agent.route_after_fallback(
        {"error": None}
    ) == "__end__"


if __name__ == "__main__":

    for name, func in list(globals().items()):

        if name.startswith("test_") and callable(func):
            func()
            print(f"PASSED: {name}")

    print("\nAll agent tests passed!")