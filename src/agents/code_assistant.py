from src.agents.prompt_builder import build_repository_prompt
from src.agents.repository_agent import RepositoryAgent
from src.utils.llm_client import GeminiClient


class CodeAssistant:
    """AI assistant for understanding and explaining Python repositories."""

    def __init__(self):
        self.repository_agent = RepositoryAgent()
        self.llm_client = None
        self.is_ready = False

    def load_repository(self, repository_path: str) -> dict:
        """Scan and index a repository."""

        result = self.repository_agent.load_repository(repository_path)
        self.is_ready = True

        return result

    def ask(self, question: str, top_k: int = 5) -> dict:
        """Retrieve relevant code and generate an AI answer."""

        if not self.is_ready:
            raise ValueError("Load a repository before asking questions.")

        if not question.strip():
            raise ValueError("Question cannot be empty.")

        investigation = self.repository_agent.investigate(
            question,
            top_k,
        )

        prompt = build_repository_prompt(
            question,
            investigation["search_results"],
        )

        if self.llm_client is None:
            self.llm_client = GeminiClient()

        answer = self.llm_client.generate_response(prompt)

        return {
            "question": question,
            "answer": answer,
            "sources": [
                {
                    "file_path": result["chunk"].get(
                        "relative_path",
                        result["chunk"].get("file_path"),
                    ),
                    "start_line": result["chunk"]["start_line"],
                    "end_line": result["chunk"]["end_line"],
                    "score": result["score"],
                }
                for result in investigation["search_results"]
            ],
        }