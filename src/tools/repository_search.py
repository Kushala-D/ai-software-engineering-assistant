from src.tools.code_chunker import chunk_code
from src.tools.code_indexer import CodeIndexer
from src.tools.repository_scanner import (
    read_python_file,
    scan_repository,
)


class RepositorySearch:
    """Scan, index, and search a Python repository."""

    def __init__(self):
        self.indexer = CodeIndexer()
        self.is_indexed = False

    def index_repository(self, repository_path: str) -> int:
        """Scan a repository and index its Python source code."""

        from pathlib import Path

        root = Path(repository_path).resolve()
        python_files = scan_repository(repository_path)
        python_files = [
            file_path
            for file_path in python_files
            if "tests" not in file_path.relative_to(root).parts
        ]

        all_chunks = []
        for file_path in python_files:
            source_code = read_python_file(file_path)

            chunks = chunk_code(source_code)

            for chunk in chunks:
                chunk["file_path"] = str(file_path)
                chunk["relative_path"] = file_path.relative_to(root).as_posix()
                all_chunks.append(chunk)

        if not all_chunks:
            raise ValueError("No Python code found in repository.")

        self.indexer.build_index(all_chunks)
        self.is_indexed = True

        return len(all_chunks)

    def search_code(self, query: str, top_k: int = 5) -> list[dict]:
        """Search indexed repository code."""

        if not self.is_indexed:
            raise ValueError("Index the repository before searching.")

        return self.indexer.search(query, top_k)