from unittest.mock import MagicMock, patch

import pytest

from src.agents.workflow import SoftwareEngineeringWorkflow


@patch("src.agents.workflow.CodeAssistant")
def test_load_repository(mock_assistant):
    workflow = SoftwareEngineeringWorkflow()

    mock_assistant.return_value.load_repository.return_value = {
        "indexed_chunks": 10
    }

    result = workflow.load_repository("sample_repo")

    assert result["indexed_chunks"] == 10
    mock_assistant.return_value.load_repository.assert_called_once_with(
        "sample_repo"
    )


@patch("src.agents.workflow.CodeAssistant")
def test_ask_question(mock_assistant):
    workflow = SoftwareEngineeringWorkflow()

    workflow.code_assistant = MagicMock()
    workflow.code_assistant.ask.return_value = {
        "answer": "The function adds two numbers."
    }

    result = workflow.ask_question("Explain the add function.")

    assert result["answer"] == "The function adds two numbers."


@patch("src.agents.workflow.CodeReviewer")
def test_review_code(mock_reviewer):
    workflow = SoftwareEngineeringWorkflow()

    mock_reviewer.return_value.review_code.return_value = {
        "file_path": "calculator.py",
        "review": "No issues found."
    }

    result = workflow.review_code(
        "def add(a, b): return a + b",
        "calculator.py",
    )

    assert result["review"] == "No issues found."


@patch("src.agents.workflow.TestGenerator")
def test_generate_tests(mock_generator):
    workflow = SoftwareEngineeringWorkflow()

    mock_generator.return_value.generate_tests.return_value = {
        "file_path": "calculator.py",
        "test_code": "def test_add(): pass"
    }

    result = workflow.generate_tests(
        "def add(a, b): return a + b",
        "calculator.py",
    )

    assert "def test_add()" in result["test_code"]


def test_ask_question_rejects_unloaded_repository():
    workflow = SoftwareEngineeringWorkflow()

    with pytest.raises(ValueError, match="Load a repository"):
        workflow.ask_question("Explain the code.")