import pytest

from unittest.mock import patch, MagicMock

from src.utils.llm_client import GeminiClient

from src.utils.config import GEMINI_MODEL


def test_client_requires_api_key():
    with patch("src.utils.llm_client.GOOGLE_API_KEY", None):
        with pytest.raises(ValueError, match="GOOGLE_API_KEY"):
            GeminiClient()


def test_generate_response_rejects_empty_prompt():
    with patch("src.utils.llm_client.GOOGLE_API_KEY", "test-key"):
        client = GeminiClient()

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        client.generate_response("")


def test_generate_response_calls_gemini():
    with patch("src.utils.llm_client.GOOGLE_API_KEY", "test-key"):
        client = GeminiClient()

    mock_response = MagicMock()
    mock_response.text = "This is a test response."

    client.client.models.generate_content = MagicMock(
        return_value=mock_response
    )

    result = client.generate_response("Explain this function.")

    assert result == "This is a test response."
    client.client.models.generate_content.assert_called_once_with(
        model=GEMINI_MODEL,
        contents="Explain this function.",
    )