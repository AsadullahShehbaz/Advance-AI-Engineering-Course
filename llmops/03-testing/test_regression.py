
"""
Regression Testing
Detecting quality degradation after application changes
"""

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langsmith import traceable

import json

load_dotenv()


class RegressionTestRunner:

    def __init__(self):

        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0
        )

        self.evaluator = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0
        )

        self.prompt = ChatPromptTemplate.from_template(
            "Answer this question accurately: {question}"
        )

        self.chain = self.prompt | self.llm

    def evaluate_response(
        self,
        question: str,
        response: str,
        expected: str
    ) -> dict:

        eval_prompt = f"""
        Evaluate the response against the expected answer.

        Question: {question}
        Actual response: {response}
        Expected answer: {expected}

        Give an overall quality score from 1 to 10.

        Return ONLY JSON:
        {{"overall": 8}}
        """

        result = self.evaluator.invoke(eval_prompt)

        try:
            scores = json.loads(result.content)

            overall = scores["overall"]

            if not isinstance(overall, (int, float)):
                raise ValueError("Score must be numeric")

            if not 1 <= overall <= 10:
                raise ValueError("Score must be between 1 and 10")

            return scores

        except (json.JSONDecodeError, KeyError, ValueError):
            return {"overall": 0, "error": "Invalid evaluation"}

    @traceable(name="regression_test")
    def run(self, test_cases: list[dict]) -> dict:

        results = []

        for case in test_cases:

            # Generate response
            response = self.chain.invoke({
                "question": case["input"]
            })

            # Evaluate response
            scores = self.evaluate_response(
                question=case["input"],
                response=response.content,
                expected=case["expected"]
            )

            overall = scores.get("overall", 0)

            results.append({
                "input": case["input"],
                "response": response.content,
                "expected": case["expected"],
                "scores": scores,
                "passed": overall >= 7
            })

        total = len(results)

        average_score = (
            sum(r["scores"].get("overall", 0) for r in results)
            / total if total else 0
        )

        return {
            "total": total,
            "passed": sum(r["passed"] for r in results),
            "failed": sum(not r["passed"] for r in results),
            "average_score": average_score,
            "results": results
        }


def main():

    test_cases = [
        {
            "input": "What is Python?",
            "expected": "Python is a programming language."
        },
        {
            "input": "What is 10 * 5?",
            "expected": "50"
        },
        {
            "input": "What is an API?",
            "expected": "An API allows software applications to communicate."
        }
    ]

    runner = RegressionTestRunner()

    results = runner.run(test_cases)

    print("\nRegression Testing Results")
    print("=" * 45)

    print(f"Total: {results['total']}")
    print(f"Passed: {results['passed']}")
    print(f"Failed: {results['failed']}")
    print(f"Average Score: {results['average_score']:.1f}/10")

    for result in results["results"]:

        status = "PASSED" if result["passed"] else "FAILED"

        print(f"\n{status}: {result['input']}")
        print(f"Response: {result['response']}")
        print(f"Score: {result['scores'].get('overall', 0)}/10")


if __name__ == "__main__":
    main()
