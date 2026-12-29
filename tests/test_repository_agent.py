import pytest

from src.agents.repository_agent import RepositoryAgent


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


def test_repository_agent_loads_repository(tmp_path):
    repository_path = create_repository(tmp_path)

    agent = RepositoryAgent()
    result = agent.load_repository(str(repository_path))

    assert agent.is_ready is True
    assert result["summary"]["file_count"] == 1
    assert result["indexed_chunks"] > 0


def test_repository_agent_investigates_question(tmp_path):
    repository_path = create_repository(tmp_path)

    agent = RepositoryAgent()
    agent.load_repository(str(repository_path))

    result = agent.investigate("How does the calculator add numbers?")

    assert result["query"] == "How does the calculator add numbers?"
    assert len(result["search_results"]) > 0


def test_repository_agent_rejects_question_before_loading():
    agent = RepositoryAgent()

    with pytest.raises(ValueError, match="Load a repository"):
        agent.investigate("Find the calculator")


def test_repository_agent_rejects_empty_question(tmp_path):
    repository_path = create_repository(tmp_path)

    agent = RepositoryAgent()
    agent.load_repository(str(repository_path))

    with pytest.raises(ValueError, match="Question cannot be empty"):
        agent.investigate("   ")