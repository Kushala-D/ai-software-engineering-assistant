from src.tools.repository_analyzer import analyze_repository
from src.tools.repository_search import RepositorySearch


class RepositoryIntelligence:
    """Combine repository analysis and code search."""

    def __init__(self):
        self.repository_search = RepositorySearch()
        self.repository_summary = None

    def index_repository(self, repository_path: str) -> dict:
        """Analyze and index a repository."""

        self.repository_summary = analyze_repository(repository_path)

        chunk_count = self.repository_search.index_repository(
            repository_path
        )

        return {
            "summary": self.repository_summary,
            "indexed_chunks": chunk_count,
        }

    def ask_codebase(self, query: str, top_k: int = 5) -> dict:
        """Retrieve repository information relevant to a query."""

        if self.repository_summary is None:
            raise ValueError("Index the repository before asking questions.")

        search_results = self.repository_search.search_code(
            query,
            top_k,
        )

        return {
            "query": query,
            "repository_summary": self.repository_summary,
            "search_results": search_results,
        }