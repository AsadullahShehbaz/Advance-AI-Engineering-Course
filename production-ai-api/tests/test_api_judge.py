"""
LLM-as-a-Judge Testing for the API
Send real questions to /chat, then let a second LLM grade the answers
"""

import json
import time
from unittest.mock import Mock

import httpx
from dotenv import load_dotenv
from langchain_core.messages import AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

load_dotenv()

BASE_URL = "http://localhost:8000"
RATE_WINDOW = 30  # must match RATE_LIMIT_WINDOW in your .env
PASS_SCORE = 7  # an answer passes if the judge's "overall" is at least this

# Tip: use a DIFFERENT model than the one inside your API,
# because models tend to grade their own answers too kindly.
JUDGE_MODEL = "openai/gpt-oss-120b"

TEST_CASES = [
    {
        "question": "What is Docker?",
        "reference": "Docker is a platform that packages applications and their dependencies into containers.",
    },
    {
        "question": "How do vaccines work?",
        "reference": "Vaccines train the immune system to recognize and fight a germ without causing the disease.",
    },
    {
        "question": "Explain TCP vs UDP",
        "reference": "TCP is reliable and ordered with a connection; UDP is faster but has no delivery guarantee.",
    },
    {
        "question": "How does GPS work?",
        "reference": "GPS receivers calculate position by measuring signal travel time from several satellites.",
    },
]


class LLMJudge:
    """Grade an answer from 1 to 10 on four criteria."""

    REQUIRED = ["correctness", "relevance", "clarity", "completeness", "overall"]

    def __init__(self, llm=None):
        # Same trick as QAChain in your unit tests: pass a Mock to avoid real calls
        self.llm = llm or ChatGroq(model=JUDGE_MODEL, temperature=0)

        self.eval_prompt = ChatPromptTemplate.from_template(
            """
            Evaluate the response on a scale of 1-10.

            Question: {question}
            Response: {response}
            Reference: {reference}

            Evaluate:
            1. Correctness
            2. Relevance
            3. Clarity
            4. Completeness

            Return ONLY valid JSON:
            {{
                "correctness": 8,
                "relevance": 9,
                "clarity": 9,
                "completeness": 8,
                "overall": 9
            }}
            """
        )

    @staticmethod
    def _strip_code_fence(text: str) -> str:
        """LLMs sometimes wrap JSON in ```json ... ```. Remove that wrapper."""
        text = text.strip()
        if text.startswith("```"):
            text = text.strip("`").removeprefix("json").strip()
        return text

    def evaluate(self, question: str, response: str, reference: str = "") -> dict:
        prompt = self.eval_prompt.format(
            question=question,
            response=response,
            reference=reference or "Not provided",
        )

        result = self.llm.invoke(prompt)

        try:
            scores = json.loads(self._strip_code_fence(result.content))

            for key in self.REQUIRED:
                if key not in scores:
                    raise ValueError(f"Missing score: {key}")

                if not isinstance(scores[key], (int, float)):
                    raise ValueError(f"Invalid score: {key}")

                if not 1 <= scores[key] <= 10:
                    raise ValueError(f"Score out of range: {key}")

            return scores

        except (json.JSONDecodeError, ValueError) as error:
            return {"error": str(error)}


# ============================================================
# Online test (is the LLM's ANSWER good?)
# ============================================================

class ChatAPIJudgeSuite:

    def __init__(self, judge=None):
        self.judge = judge or LLMJudge()
        self.client = httpx.Client(base_url=BASE_URL, timeout=60)

    def ask_api(self, question: str) -> dict:
        """Call /chat. If we hit the rate limit (429), wait and try again."""
        for _ in range(3):
            response = self.client.post("/chat", json={"message": question,"thread_id":"221220"})

            if response.status_code != 429:
                response.raise_for_status()
                return response.json()

            wait = int(response.headers.get("Retry-After", RATE_WINDOW)) + 1  # +1: rounding safety
            print(f"  Rate limited. Waiting {wait}s...")
            time.sleep(wait)

        raise RuntimeError("Still rate limited after 3 tries")

    def run_tests(self) -> list[dict]:
        results = []

        for case in TEST_CASES:
            data = self.ask_api(case["question"])

            scores = self.judge.evaluate(
                question=case["question"],
                response=data["response"],
                reference=case["reference"],
            )

            overall = scores.get("overall", 0)

            results.append(
                {
                    "question": case["question"],
                    "response": data["response"],
                    "cached": data["cached"],
                    "scores": scores,
                    "passed": "error" not in scores and overall >= PASS_SCORE,
                }
            )

        return results


def main():
    suite = ChatAPIJudgeSuite()

    results = suite.run_tests()

    passed = sum(r["passed"] for r in results)

    print("\nChat API Judge Results")
    print("-" * 40)

    for result in results:
        status = "PASSED" if result["passed"] else "FAILED"

        print(f"\n{status}: {result['question']}")
        print(f"Response: {result['response'][:80]}...")
        print(f"Cached: {result['cached']}")
        print(f"Scores: {result['scores']}")

    average = sum(r["scores"].get("overall", 0) for r in results) / len(results)

    print("\nSummary:")
    print(f"Passed: {passed}/{len(results)}")
    print(f"Failed: {len(results) - passed}/{len(results)}")
    print(f"Average overall score: {average:.1f}/10")


if __name__ == "__main__":
    main()