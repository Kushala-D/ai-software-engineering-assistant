import pytest

from src.tools.code_chunker import chunk_code


def test_chunk_code_splits_large_source():
    code = "\n".join(f"line {i}" for i in range(1, 121))

    chunks = chunk_code(code, chunk_size=50, overlap=5)

    assert len(chunks) == 3
    assert chunks[0]["start_line"] == 1
    assert chunks[0]["end_line"] == 50
    assert chunks[1]["start_line"] == 46
    assert chunks[1]["end_line"] == 95
    assert chunks[2]["start_line"] == 91
    assert chunks[2]["end_line"] == 120


def test_chunk_code_handles_small_source():
    chunks = chunk_code("line 1\nline 2")

    assert len(chunks) == 1
    assert chunks[0]["content"] == "line 1\nline 2"


def test_chunk_code_handles_empty_source():
    assert chunk_code("") == []


def test_chunk_code_rejects_invalid_chunk_size():
    with pytest.raises(ValueError):
        chunk_code("some code", chunk_size=0)


def test_chunk_code_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_code("some code", chunk_size=10, overlap=10)