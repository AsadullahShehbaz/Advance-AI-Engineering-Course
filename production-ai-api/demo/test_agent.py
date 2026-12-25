from app.agent import ProductionAgent
from dotenv import load_dotenv

load_dotenv()
agent = ProductionAgent()

questions = [
    "What is LangGraph in one sentence?",
    "Explain the purpose of LangGraph state.",
    "What is the difference between LangChain and LangGraph?",
]

for question in questions:
    result = agent.invoke(question)

    print("\nQuestion:", question)
    print("Response:", result["response"])
    print("Model:", result["model_used"])
    print("Error:", result["error"])
    print("Attempts:", result["try_count"])