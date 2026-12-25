"""
LLM Evaluation
Evaluating LLM responses using an LLM-as-a-Judge
"""
import json
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langsmith import traceable

load_dotenv()

class LLMEvaluator:
    """Evaluate LLM responses on multiple dimensions."""

    def __init__(self):

        self.llm = ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0
        )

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

    @traceable(name="evaluate_response")
    def evaluate(
        self,
        question: str,
        response: str,
        reference: str = ""
    ) -> dict:

        prompt = self.eval_prompt.format(
            question=question,
            response=response,
            reference=reference or "Not provided"
        )

        result = self.llm.invoke(prompt)

        try:
            scores = json.loads(result.content)

            # Validate score ranges
            required = [
                "correctness",
                "relevance",
                "clarity",
                "completeness",
                "overall"
            ]

            for key in required:
                if key not in scores:
                    raise ValueError(f"Missing score: {key}")

                if not isinstance(scores[key], (int, float)):
                    raise ValueError(f"Invalid score: {key}")

                if not 1 <= scores[key] <= 10:
                    raise ValueError(f"Score out of range: {key}")

            return scores

        except (json.JSONDecodeError, ValueError) as error:
            return {"error": str(error)}


def main():

    evaluator = LLMEvaluator()

    question = "Explain machine learning in simple terms."

    response = (
        "Machine learning allows computers to learn "
        "patterns from data instead of being explicitly programmed."
    )

    reference = (
        "Machine learning is a branch of AI where "
        "computers learn patterns from data."
    )

    scores = evaluator.evaluate(
        question=question,
        response=response,
        reference=reference
    )

    print("\nLLM Evaluation Results")
    print("-" * 40)

    for metric, score in scores.items():
        print(f"{metric}: {score}")


if __name__ == "__main__":
    main()
