
import os
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langchain.agents import create_agent

load_dotenv()

# 1. Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

# 2. Initialize Tavily search tool
tavily = TavilySearch(
    max_results=3
)

# 3. Create LangGraph agent
agent = create_agent(
    model=llm,
    tools=[tavily],
    system_prompt=(
        "You are a helpful AI research assistant. "
        "Use Tavily search when you need current information. "
        "Provide clear and accurate answers based on search results."
    )
)

# 4. Run the agent
if __name__ == "__main__":

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "What are the latest developments in AI agents?"
                }
            ]
        }
    )

    # Print final response
    print(response["messages"][-1].content)
