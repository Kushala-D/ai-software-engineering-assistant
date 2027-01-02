from unittest.mock import MagicMock, patch

import pytest

from src.agents.code_reviewer import CodeReviewer


@patch("src.agents.code_reviewer.GeminiClient")
def test_review_code_returns_review(mock_gemini):
    reviewer = CodeReviewer()

    reviewer.llm_client.generate_response = MagicMock(
        return_value="Potential bug: missing input validation."
    )

    result = reviewer.review_code(
        "def divide(a, b):\n    return a / b",
        "src/calculator.py",
    )

    assert result["file_path"] == "src/calculator.py"
    assert "missing input validation" in result["review"]


@patch("src.agents.code_reviewer.GeminiClient")
def test_review_code_uses_file_path(mock_gemini):
    reviewer = CodeReviewer()

    reviewer.llm_client.generate_response = MagicMock(
        return_value="No issues found."
    )

    reviewer.review_code(
        "def add(a, b):\n    return a + b",
        "src/math_utils.py",
    )

    prompt = (
        reviewer.llm_client.generate_response.call_args.args[0]
    )

    assert "src/math_utils.py" in prompt


@patch("src.agents.code_reviewer.GeminiClient")
def test_review_code_rejects_empty_source(mock_gemini):
    reviewer = CodeReviewer()

    with pytest.raises(ValueError, match="Source code cannot be empty"):
        reviewer.review_code(" ")