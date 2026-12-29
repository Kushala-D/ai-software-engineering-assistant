from src.agents.code_assistant import CodeAssistant
from src.agents.code_reviewer import CodeReviewer
from src.agents.test_generator import TestGenerator


class SoftwareEngineeringWorkflow:
    """Coordinate AI-powered software engineering tasks."""

    def __init__(self):
        self.code_assistant = None
        self.code_reviewer = None
        self.test_generator = None

    def load_repository(self, repository_path: str) -> dict:
        """Load a repository for code understanding."""

        if self.code_assistant is None:
            self.code_assistant = CodeAssistant()

        return self.code_assistant.load_repository(repository_path)

    def ask_question(self, question: str, top_k: int = 5) -> dict:
        """Answer questions about the loaded repository."""

        if self.code_assistant is None:
            raise ValueError("Load a repository before asking questions.")

        return self.code_assistant.ask(question, top_k)

    def review_code(
        self,
        source_code: str,
        file_path: str = "Unknown file",
    ) -> dict:
        """Review Python source code."""

        if self.code_reviewer is None:
            self.code_reviewer = CodeReviewer()

        return self.code_reviewer.review_code(
            source_code,
            file_path,
        )

    def generate_tests(
        self,
        source_code: str,
        file_path: str = "Unknown file",
    ) -> dict:
        """Generate pytest tests for Python source code."""

        if self.test_generator is None:
            self.test_generator = TestGenerator()

        return self.test_generator.generate_tests(
            source_code,
            file_path,
        )