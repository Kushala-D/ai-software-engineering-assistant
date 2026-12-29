from src.tools.repository_intelligence import RepositoryIntelligence


class RepositoryAgent:
    """Agent that answers questions about a Python repository."""

    def __init__(self):
        self.intelligence = RepositoryIntelligence()
        self.is_ready = False

    def load_repository(self, repository_path: str) -> dict:
        """Load and index a repository."""

        result = self.intelligence.index_repository(repository_path)
        self.is_ready = True

        return result

    def investigate(self, question: str, top_k: int = 5) -> dict:
        """Retrieve relevant repository information."""

        if not self.is_ready:
            raise ValueError("Load a repository before asking questions.")

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        return self.intelligence.ask_codebase(
            question,
            top_k,
        )