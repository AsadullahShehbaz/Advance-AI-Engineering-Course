from langsmith import traceable
from dotenv import load_dotenv
import os

load_dotenv()

@traceable(name="basic-function")
def basic_chain():
    return "Research completed successfully!"

result = basic_chain()
print(result)
