from src.utils.llm_client import GeminiClient


class CodeReviewer:
    """Review Python code using Gemini."""

    def __init__(self):
        self.llm_client = GeminiClient()

    def review_code(
        self,
        source_code: str,
        file_path: str = "Unknown file",
    ) -> dict:
        """Review source code and return improvement suggestions."""

        if not source_code.strip():
            raise ValueError("Source code cannot be empty.")

        prompt = f"""
You are an experienced senior software engineer
performing a detailed Python code review.

Review the following source code.

File: {file_path}

Analyze these areas:
1. Potential bugs and logical errors.
2. Code quality and readability.
3. Security vulnerabilities.
4. Performance issues.
5. Error handling.
6. Recommended improvements.

Instructions:
- Only report issues supported by the supplied code.
- Do not invent bugs or vulnerabilities.
- Explain why each identified issue matters.
- Suggest practical improvements.
- If no issues are found, clearly state that.
- Do not claim that the code is secure without sufficient evidence.

Source code:

{source_code}

Provide your code review:
"""

        review = self.llm_client.generate_response(prompt)

        return {
            "file_path": file_path,
            "review": review,
        }