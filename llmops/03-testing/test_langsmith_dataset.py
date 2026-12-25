"""
LangSmith Evaluation Datasets
Persistent datasets and experiment comparison
"""

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langsmith import Client, traceable, evaluate

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()


# ============================================================
# 1. Setup
# ============================================================

client = Client()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

eval_llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

DATASET_NAME = "qa-evaluation-dataset"


# ============================================================
# 2. Create Evaluation Dataset
# ============================================================

def create_eval_dataset():

    # Reuse dataset if it already exists
    existing = list(
        client.list_datasets(
            dataset_name=DATASET_NAME
        )
    )

    if existing:
        print("Dataset already exists.")
        return DATASET_NAME

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="Q&A evaluation dataset"
    )

    examples = [
        {
            "question": "What is Python?",
            "answer": "Python is a programming language."
        },
        {
            "question": "What is 15 * 4?",
            "answer": "60"
        },
        {
            "question": "What does HTML stand for?",
            "answer": "HyperText Markup Language"
        },
        {
            "question": "What is the capital of Turkey?",
            "answer": "Ankara"
        }
    ]

    for example in examples:

        client.create_example(
            inputs={
                "question": example["question"]
            },
            outputs={
                "answer": example["answer"]
            },
            dataset_id=dataset.id
        )

    print(f"Created dataset: {DATASET_NAME}")

    return DATASET_NAME


# ============================================================
# 3. Define Target Application (Version 1)
# ============================================================

prompt_v1 = ChatPromptTemplate.from_template(
    "Answer this question concisely: {question}"
)

chain_v1 = prompt_v1 | llm


@traceable(name="qa_target_v1")
def qa_target_v1(inputs: dict) -> dict:

    response = chain_v1.invoke({
        "question": inputs["question"]
    })

    return {
        "answer": response.content
    }


# ============================================================
# 4. LLM-as-Judge Evaluators (plain functions)
# ============================================================

class CorrectnessGrade(BaseModel):
    reasoning: str = Field(
        description="One short sentence explaining the verdict"
    )
    correct: bool = Field(
        description="True if the answer matches the reference"
    )


class HelpfulnessGrade(BaseModel):
    reasoning: str = Field(
        description="One short sentence explaining the verdict"
    )
    helpful: bool = Field(
        description="True if the answer is clear, relevant and useful"
    )


def correctness_evaluator(
    inputs: dict,
    outputs: dict,
    reference_outputs: dict
) -> dict:

    grader = eval_llm.with_structured_output(CorrectnessGrade)

    grade = grader.invoke([
        (
            "system",
            "You grade answers against a reference answer. "
            "Be strict about facts, lenient about wording."
        ),
        (
            "user",
            f"Question: {inputs['question']}\n"
            f"Reference answer: {reference_outputs['answer']}\n"
            f"Student answer: {outputs['answer']}"
        )
    ])

    return {
        "key": "correctness",
        "score": int(grade.correct),
        "comment": grade.reasoning
    }


def helpfulness_evaluator(
    inputs: dict,
    outputs: dict
) -> dict:

    grader = eval_llm.with_structured_output(HelpfulnessGrade)

    grade = grader.invoke([
        (
            "system",
            "You judge whether a response is helpful, "
            "clear and relevant."
        ),
        (
            "user",
            f"Question: {inputs['question']}\n"
            f"Response: {outputs['answer']}"
        )
    ])

    return {
        "key": "helpfulness",
        "score": int(grade.helpful),
        "comment": grade.reasoning
    }


# ============================================================
# 5. Custom Evaluator (keyword match)
# ============================================================

def contains_answer(
    outputs: dict,
    reference_outputs: dict
) -> dict:

    prediction = outputs.get("answer", "").lower()
    reference = reference_outputs.get("answer", "").lower()

    keywords = [
        word.strip(".,!?")
        for word in reference.split()
        if len(word.strip(".,!?")) > 3
    ]

    if not keywords:
        # Short answers like "60": direct substring check
        score = float(reference.strip(".,!? ") in prediction)
    else:
        matches = sum(
            1 for word in keywords
            if word in prediction
        )
        score = matches / len(keywords)

    return {
        "key": "contains_answer",
        "score": score
    }


# ============================================================
# 6. Run Evaluation
# ============================================================

def run_evaluation(dataset_name):

    print("\nRunning Version 1 Evaluation...")

    results = evaluate(
        qa_target_v1,
        data=dataset_name,
        evaluators=[
            correctness_evaluator,
            helpfulness_evaluator,
            contains_answer
        ],
        experiment_prefix="qa-chain-v1",
        max_concurrency=2
    )

    print("Version 1 evaluation completed.")

    return results


# ============================================================
# 7. Compare Experiments (Version 2)
# ============================================================

def run_comparison(dataset_name):

    prompt_v2 = ChatPromptTemplate.from_template(
        """
        Answer the question accurately and clearly.

        Be concise and provide factual information.

        Question: {question}
        """
    )

    chain_v2 = prompt_v2 | llm

    @traceable(name="qa_target_v2")
    def qa_target_v2(inputs: dict) -> dict:

        response = chain_v2.invoke({
            "question": inputs["question"]
        })

        return {
            "answer": response.content
        }

    print("\nRunning Version 2 Evaluation...")

    results = evaluate(
        qa_target_v2,
        data=dataset_name,
        evaluators=[
            correctness_evaluator,
            helpfulness_evaluator,
            contains_answer
        ],
        experiment_prefix="qa-chain-v2",
        max_concurrency=2
    )

    print("Version 2 evaluation completed.")

    return results


# ============================================================
# 8. Main
# ============================================================

if __name__ == "__main__":

    # Create or reuse dataset
    dataset_name = create_eval_dataset()

    # Experiment 1
    results_v1 = run_evaluation(dataset_name)

    # Experiment 2
    results_v2 = run_comparison(dataset_name)

    print("\nBoth experiments completed!")

    print(
        "Open LangSmith → Datasets & Experiments "
        "to compare qa-chain-v1 and qa-chain-v2."
    )