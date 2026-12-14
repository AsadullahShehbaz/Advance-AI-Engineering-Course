
"""
Integration Testing
Testing LLM applications with real API calls
"""

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langsmith import traceable

load_dotenv()


class IntegrationTestSuite:

    def __init__(self):
        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0
        )

        self.prompt = ChatPromptTemplate.from_template(
            "Answer this question concisely: {question}"
        )

        self.chain = self.prompt | self.llm

    @traceable(name="integration_test")
    def run_tests(self):

        test_cases = [
            {
                "question": "What is 2 + 2?",
                "expected": ["4", "four"]
            },
            {
                "question": "What color is the sky on a clear day?",
                "expected": ["blue"]
            },
            {
                "question": "What is Python?",
                "expected": ["programming language"]
            }
        ]

        results = []

        for case in test_cases:

            response = self.chain.invoke({
                "question": case["question"]
            })

            answer = response.content.lower()

            passed = any(
                expected in answer
                for expected in case["expected"]
            )

            results.append({
                "question": case["question"],
                "response": response.content,
                "passed": passed
            })

        return results


def main():

    suite = IntegrationTestSuite()

    results = suite.run_tests()

    passed = sum(r["passed"] for r in results)

    print("\nIntegration Test Results")
    print("-" * 40)

    for result in results:

        status = "PASSED" if result["passed"] else "FAILED"

        print(f"\n{status}: {result['question']}")
        print(f"Response: {result['response']}")

    print("\nSummary:")
    print(f"Passed: {passed}/{len(results)}")
    print(f"Failed: {len(results) - passed}/{len(results)}")


if __name__ == "__main__":
    main()
