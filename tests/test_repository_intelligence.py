import pytest

from src.tools.repository_intelligence import RepositoryIntelligence


def create_repository(tmp_path):
    source_dir = tmp_path / "src"
    source_dir.mkdir()

    (source_dir / "calculator.py").write_text(
        "class Calculator:\n"
        "    def add(self, a, b):\n"
        "        return a + b\n",
        encoding="utf-8",
    )

    return tmp_path


def test_repository_intelligence_indexes_repository(tmp_path):
    repository_path = create_repository(tmp_path)

    assistant = RepositoryIntelligence()
    result = assistant.index_repository(str(repository_path))

    assert result["summary"]["file_count"] == 1
    assert result["summary"]["total_classes"] == 1
    assert result["summary"]["total_functions"] == 1
    assert result["indexed_chunks"] > 0


def test_repository_intelligence_searches_codebase(tmp_path):
    repository_path = create_repository(tmp_path)

    assistant = RepositoryIntelligence()
    assistant.index_repository(str(repository_path))

    result = assistant.ask_codebase("calculator add function")

    assert result["query"] == "calculator add function"
    assert len(result["search_results"]) > 0
    assert "calculator.py" in result["search_results"][0]["chunk"]["relative_path"]


def test_repository_intelligence_rejects_questions_before_indexing():
    assistant = RepositoryIntelligence()

    with pytest.raises(ValueError, match="Index the repository"):
        assistant.ask_codebase("find calculator")


def test_repository_intelligence_rejects_empty_repository(tmp_path):
    assistant = RepositoryIntelligence()

    with pytest.raises(ValueError, match="No Python files found"):
        assistant.index_repository(str(tmp_path))