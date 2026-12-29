from src.utils.llm_client import GeminiClient


class TestGenerator:
    """Generate pytest unit tests using Gemini."""

    def __init__(self):
        self.llm_client = GeminiClient()

    def generate_tests(
        self,
        source_code: str,
        file_path: str = "Unknown file",
    ) -> dict:
        """Generate pytest tests for the supplied Python code."""

        if not source_code.strip():
            raise ValueError("Source code cannot be empty.")

        prompt = f"""
You are an experienced Python test engineer.

Generate pytest unit tests for the following Python source code.

Source file: {file_path}

Requirements:
1. Cover normal use cases.
2. Cover edge cases and boundary conditions.
3. Test invalid inputs where appropriate.
4. Use pytest conventions.
5. Use mocks when external dependencies are involved.
6. Do not invent functions or classes that are absent from the source.
7. Do not execute the generated tests.
8. Return only Python test code without Markdown code fences.
9. Include necessary imports.
10. Do not modify the original source code.

Source code:

{source_code}

Generated pytest tests:
"""

        generated_tests = self.llm_client.generate_response(prompt)

        return {
            "file_path": file_path,
            "test_code": generated_tests,
        }