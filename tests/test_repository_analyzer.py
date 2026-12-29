import pytest

from src.tools.repository_analyzer import analyze_repository


def test_analyze_repository_counts_files_and_functions(tmp_path):
    source_dir = tmp_path / "src"
    source_dir.mkdir()

    (source_dir / "first.py").write_text(
        "def calculate_sum():\n    return 10\n",
        encoding="utf-8",
    )

    (source_dir / "second.py").write_text(
        "class Calculator:\n    pass\n",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["file_count"] == 2
    assert result["total_functions"] == 1
    assert result["total_classes"] == 1
    assert result["total_lines"] == 4


def test_analyze_repository_includes_file_summaries(tmp_path):
    source_dir = tmp_path / "src"
    source_dir.mkdir()

    (source_dir / "example.py").write_text(
        "def hello():\n    return 'Hello'\n",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert len(result["files"]) == 1
    assert result["files"][0]["function_names"] == ["hello"]


def test_analyze_repository_rejects_empty_repository(tmp_path):
    with pytest.raises(ValueError, match="No Python files found"):
        analyze_repository(str(tmp_path))


def test_analyze_repository_rejects_invalid_path(tmp_path):
    invalid_path = tmp_path / "missing"

    with pytest.raises(ValueError, match="Invalid repository directory"):
        analyze_repository(str(invalid_path))

def test_analyze_repository_includes_relative_paths(tmp_path):
    source_dir = tmp_path / "src"
    source_dir.mkdir()

    source_file = source_dir / "example.py"
    source_file.write_text(
        "def hello():\n    return 'Hello'\n",
        encoding="utf-8",
    )

    result = analyze_repository(str(tmp_path))

    assert result["files"][0]["relative_path"] == "src\\example.py"