from unittest.mock import MagicMock, patch

import pytest

from src.agents.code_assistant import CodeAssistant


@patch("src.agents.code_assistant.GeminiClient")
def test_load_repository(mock_gemini):
    assistant = CodeAssistant()

    assistant.repository_agent.load_repository = MagicMock(
        return_value={"indexed_chunks": 5}
    )

    result = assistant.load_repository("sample_repo")

    assert assistant.is_ready is True
    assert result["indexed_chunks"] == 5


@patch("src.agents.code_assistant.GeminiClient")
def test_ask_returns_ai_answer_and_sources(mock_gemini):
    assistant = CodeAssistant()
    assistant.is_ready = True

    assistant.repository_agent.investigate = MagicMock(
        return_value={
            "search_results": [
                {
                    "chunk": {
                        "relative_path": "src/calculator.py",
                        "start_line": 1,
                        "end_line": 10,
                        "content": "def add(a, b): return a + b",
                    },
                    "score": 0.85,
                }
            ]
        }
    )

    mock_gemini.return_value.generate_response = MagicMock(
        return_value="The add function returns the sum."
    )

    result = assistant.ask("Explain the add function.")

    assert result["answer"] == "The add function returns the sum."
    assert result["question"] == "Explain the add function."
    assert result["sources"][0]["file_path"] == "src/calculator.py"
    assert result["sources"][0]["start_line"] == 1


@patch("src.agents.code_assistant.GeminiClient")
def test_ask_rejects_question_before_loading(mock_gemini):
    assistant = CodeAssistant()

    with pytest.raises(ValueError, match="Load a repository"):
        assistant.ask("Explain the code.")


@patch("src.agents.code_assistant.GeminiClient")
def test_ask_rejects_empty_question(mock_gemini):
    assistant = CodeAssistant()
    assistant.is_ready = True

    with pytest.raises(ValueError, match="Question cannot be empty"):
        assistant.ask(" ")