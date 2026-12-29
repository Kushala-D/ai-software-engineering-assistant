import pytest

from src.agents.prompt_builder import build_repository_prompt


def test_build_repository_prompt_includes_question():
    results = [
        {
            "chunk": {
                "relative_path": "src/tools/calculator.py",
                "start_line": 1,
                "end_line": 10,
                "content": "def calculate_sum(a, b):\n    return a + b",
            },
            "score": 0.85,
        }
    ]

    prompt = build_repository_prompt(
        "How does calculate_sum work?",
        results,
    )

    assert "How does calculate_sum work?" in prompt


def test_build_repository_prompt_includes_source_code():
    results = [
        {
            "chunk": {
                "relative_path": "src/tools/calculator.py",
                "start_line": 1,
                "end_line": 10,
                "content": "def calculate_sum(a, b):\n    return a + b",
            },
            "score": 0.85,
        }
    ]

    prompt = build_repository_prompt("Explain the function.", results)

    assert "def calculate_sum(a, b):" in prompt
    assert "return a + b" in prompt


def test_build_repository_prompt_includes_file_path_and_lines():
    results = [
        {
            "chunk": {
                "relative_path": "src/tools/calculator.py",
                "start_line": 1,
                "end_line": 10,
                "content": "def calculate_sum(a, b):\n    return a + b",
            },
            "score": 0.85,
        }
    ]

    prompt = build_repository_prompt("Explain the code.", results)

    assert "src/tools/calculator.py" in prompt
    assert "lines 1-10" in prompt


def test_build_repository_prompt_rejects_empty_question():
    with pytest.raises(ValueError, match="Question cannot be empty"):
        build_repository_prompt(" ", [])


def test_build_repository_prompt_rejects_empty_results():
    with pytest.raises(ValueError, match="No relevant code"):
        build_repository_prompt("Explain the code.", [])