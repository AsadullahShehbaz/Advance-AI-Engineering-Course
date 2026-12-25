
from dotenv import load_dotenv

load_dotenv()

from langsmith import traceable, Client


@traceable(name="langsmith_smoke_test")
def test_tracing():
    return "LangSmith tracing is working!"


result = test_tracing()

print("Result:", result)

# Ensure queued traces are sent before the process exits.
Client().flush()

print("Tracing test completed.")
