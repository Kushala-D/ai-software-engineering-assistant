from unittest.mock import MagicMock, patch

import pytest

from src.agents.test_generator import TestGenerator


@patch("src.agents.test_generator.GeminiClient")
def test_generate_tests_returns_test_code(mock_gemini):
    generator = TestGenerator()

    generator.llm_client.generate_response = MagicMock(
        return_value="def test_add():\n    assert 1 + 1 == 2"
    )

    result = generator.generate_tests(
        "def add(a, b):\n    return a + b",
        "src/calculator.py",
    )

    assert result["file_path"] == "src/calculator.py"
    assert "def test_add():" in result["test_code"]


@patch("src.agents.test_generator.GeminiClient")
def test_generate_tests_includes_source_file_path(mock_gemini):
    generator = TestGenerator()

    generator.llm_client.generate_response = MagicMock(
        return_value="def test_add():\n    assert 1 + 1 == 2"
    )

    generator.generate_tests(
        "def add(a, b):\n    return a + b",
        "src/math_utils.py",
    )

    prompt = (
        generator.llm_client.generate_response.call_args.args[0]
    )

    assert "src/math_utils.py" in prompt
    assert "pytest" in prompt.lower()


@patch("src.agents.test_generator.GeminiClient")
def test_generate_tests_rejects_empty_source(mock_gemini):
    generator = TestGenerator()

    with pytest.raises(ValueError, match="Source code cannot be empty"):
        generator.generate_tests(" ")