import pytest

from src.tools.repository_search import RepositorySearch


def test_repository_search_indexes_python_files(tmp_path):
    (tmp_path / "calculator.py").write_text(
        "def calculate_sum(a, b):\n    return a + b",
        encoding="utf-8",
    )

    repo = RepositorySearch()
    count = repo.index_repository(str(tmp_path))

    assert count == 1
    assert repo.is_indexed is True


def test_repository_search_finds_relevant_code(tmp_path):
    (tmp_path / "calculator.py").write_text(
        "def calculate_sum(a, b):\n    return a + b",
        encoding="utf-8",
    )

    (tmp_path / "reader.py").write_text(
        "def read_file(path):\n    return open(path).read()",
        encoding="utf-8",
    )

    repo = RepositorySearch()
    repo.index_repository(str(tmp_path))

    results = repo.search_code("calculate sum", top_k=2)

    assert len(results) == 2
    assert "calculator.py" in results[0]["chunk"]["file_path"]
    assert results[0]["score"] > 0


def test_repository_search_rejects_search_before_indexing():
    repo = RepositorySearch()

    with pytest.raises(ValueError):
        repo.search_code("find a function")


def test_repository_search_rejects_empty_repository(tmp_path):
    repo = RepositorySearch()

    with pytest.raises(ValueError):
        repo.index_repository(str(tmp_path))

def test_search_results_include_relative_path(tmp_path):
    from src.tools.repository_search import RepositorySearch

    source_dir = tmp_path / "src"
    source_dir.mkdir()

    source_file = source_dir / "example.py"
    source_file.write_text(
        "def calculate_total():\n    return 100\n",
        encoding="utf-8",
    )

    repository = RepositorySearch()
    repository.index_repository(str(tmp_path))

    results = repository.search_code("calculate total", top_k=1)

    assert results[0]["chunk"]["relative_path"] == "src\\example.py"