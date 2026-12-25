
"""
Unit Testing with Mocks
Testing individual LLM application components
"""

from unittest.mock import Mock
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import AIMessage


class QAChain:
    """Simple Q&A chain."""

    def __init__(self, llm=None):
        self.llm = llm or ChatGroq(
            model="openai/gpt-oss-120b",
            temperature=0
        )

        self.prompt = ChatPromptTemplate.from_template(
            "Answer this question: {question}"
        )

    def ask(self, question: str) -> str:
        prompt_value = self.prompt.invoke(
            {"question": question}
        )

        response = self.llm.invoke(prompt_value)

        return response.content


# Test 1: Check whether the chain returns the expected answer
def test_qa_chain():
    mock_llm = Mock()

    mock_llm.invoke.return_value = AIMessage(
        content="Ankara"
    )

    chain = QAChain(llm=mock_llm)

    result = chain.ask("What is the capital of Turkey?")

    assert result == "Ankara"

    mock_llm.invoke.assert_called_once()


# Test 2: Check empty responses
def test_empty_response():
    mock_llm = Mock()

    mock_llm.invoke.return_value = AIMessage(
        content=""
    )

    chain = QAChain(llm=mock_llm)

    result = chain.ask("Test question")

    assert result == ""


# Test 3: Check multiple questions
def test_multiple_questions():
    mock_llm = Mock()

    mock_llm.invoke.return_value = AIMessage(
        content="Python is a programming language."
    )

    chain = QAChain(llm=mock_llm)

    result = chain.ask("What is Python?")

    assert "Python" in result

if __name__ == "__main__":
    test_qa_chain()
    test_empty_response()
    test_multiple_questions()

    print("All unit tests passed!")
