
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from langsmith import traceable

load_dotenv()

# Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)


# Trace this function as a tool span
@traceable(run_type="tool")
def get_context(question: str) -> str:
    # In a real application, query a knowledge base
    return "LangSmith traces are stored for 14 days on the Developer plan."


# Trace the complete assistant pipeline
@traceable(name="agent",tags=["production","research"],metadata={"version": "1.0"})
def assistant(question: str) -> str:

    # Step 1: Retrieve context
    context = get_context(question)

    # Step 2: Generate response using Groq
    response = llm.invoke([
        SystemMessage(
            content=f"""
            Answer the question using the context below.

            Context: {context}
            """
        ),
        HumanMessage(content=question)
    ])

    return response.content


if __name__ == "__main__":
    result = assistant(
        "How long are LangSmith traces stored?"
    )

    print(result)
