from google import genai

from src.utils.config import GOOGLE_API_KEY, GEMINI_MODEL


class GeminiClient:
    """Client for interacting with Google's Gemini API."""

    def __init__(self):
        if not GOOGLE_API_KEY:
            raise ValueError(
                "GOOGLE_API_KEY is not configured. "
                "Add your Gemini API key to the .env file."
            )

        self.client = genai.Client(
            api_key=GOOGLE_API_KEY
        )

    def generate_response(self, prompt: str) -> str:
        """Generate a response using Gemini."""

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        response = self.client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
        )

        return response.text