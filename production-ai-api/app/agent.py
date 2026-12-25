from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langsmith import traceable

from app.config import get_settings
from dotenv import load_dotenv

load_dotenv()
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    error: str | None
    try_count: int
    model_used: str | None

class ProductionAgent:
    def __init__(self):
        self.settings = get_settings()
        self.max_tries = self.settings.AGENT_MAX_RETRIES

        self.primary_llm = ChatGroq(
            model=self.settings.PRIMARY_MODEL,
            api_key=self.settings.GROQ_API_KEY,
            temperature=0,
        )
        self.fallback_llm = ChatGroq(
            model=self.settings.FALLBACK_MODEL,
            api_key=self.settings.GROQ_API_KEY,
            temperature=0,
        )

        self.graph = self._build_graph()

    async def process_message(self, state: AgentState) -> dict:
        messages = state["messages"]

        for attempt in range(self.max_tries):
            try:
                response = await self.primary_llm.ainvoke(messages)
                return {
                    "messages": [response],
                    "error": None,
                    "try_count": attempt + 1,
                    "model_used": "primary",
            }
            except Exception as exc:
                if attempt == self.max_tries - 1:
                    return {
                        "error": str(exc),
                        "try_count": self.max_tries,
                        "model_used": None,
                }

    async def try_fallback(self, state: AgentState) -> dict:
        try:
            response = await self.fallback_llm.ainvoke(state["messages"])
            return {
                "messages": [response],
                "error": None,
                "model_used": "fallback",
            }
        except Exception as exc:
            return {
                "error": str(exc),
                "model_used": None,
            }


    def handle_error(self, state: AgentState) -> dict:
        return {
            "messages": [
                AIMessage(
                    content=(
                        "I'm sorry, but I'm unable to process your request "
                        "right now. Please try again in a few moments."
                    )
                )
            ],
            "model_used": None,
        }
    def route_after_process(self, state: AgentState) -> str:
        if state.get("error"):
            return "fallback"
        return END

    def route_after_fallback(self, state: AgentState) -> str:
        if state.get("error"):
            return "handle_error"
        return END

    def _build_graph(self):
        builder = StateGraph(AgentState)
          # Register nodes
        builder.add_node("process", self.process_message)
        builder.add_node("fallback", self.try_fallback)
        builder.add_node("handle_error", self.handle_error)

        # Starting point
        builder.add_edge(START, "process")

        # Route after primary model
        builder.add_conditional_edges(
            "process",
            self.route_after_process,
            {"fallback": "fallback", END: END},
        )

        # Route after fallback model
        builder.add_conditional_edges(
            "fallback",
            self.route_after_fallback,
            {"handle_error": "handle_error", END: END},
        )

            # Final edge
        builder.add_edge("handle_error", END)

        return builder.compile()


    @traceable(
        name="production_agent_invoke",
        metadata={
            "component": "production-ai-api",
            "agent": "langgraph-agent",
        },
    )
    async def ainvoke(self, message: str) -> dict:
        result = await self.graph.ainvoke(
            {
                "messages": [HumanMessage(content=message)],
                "error": None,
                "try_count": 0,
                "model_used": None,
            }
        )

        last_message = result["messages"][-1]
        usage = last_message.usage_metadata or {}
        return {
        "response": result["messages"][-1].content,
        "model_used": result.get("model_used"),
        "error": result.get("error"),
        "try_count": result.get("try_count", 0),
        "input_tokens": usage.get("input_tokens", 0),
        "output_tokens": usage.get("output_tokens", 0),
    }
    
