import pytest

from src.tools.code_indexer import CodeIndexer


def test_code_indexer_builds_index():
    chunks = [
        {"content": "def calculate_sum(a, b): return a + b"},
        {"content": "def read_file(path): return open(path).read()"},
    ]

    indexer = CodeIndexer()
    indexer.build_index(chunks)

    assert indexer.vectors is not None
    assert len(indexer.chunks) == 2


def test_code_indexer_finds_relevant_code():
    chunks = [
        {"content": "def calculate_sum(a, b): return a + b"},
        {"content": "def read_file(path): return open(path).read()"},
        {"content": "def multiply_numbers(a, b): return a * b"},
    ]

    indexer = CodeIndexer()
    indexer.build_index(chunks)

    results = indexer.search("calculate sum of two numbers", top_k=2)

    assert results[0]["chunk"]["content"] == chunks[0]["content"]
    assert results[0]["score"] > 0


def test_code_indexer_rejects_empty_chunks():
    indexer = CodeIndexer()

    with pytest.raises(ValueError):
        indexer.build_index([])


def test_code_indexer_rejects_search_before_indexing():
    indexer = CodeIndexer()

    with pytest.raises(ValueError):
        indexer.search("calculate sum")


def test_code_indexer_rejects_empty_query():
    indexer = CodeIndexer()
    indexer.build_index([
        {"content": "def calculate_sum(a, b): return a + b"}
    ])

    with pytest.raises(ValueError):
        indexer.search("   ")


def test_code_indexer_rejects_invalid_top_k():
    indexer = CodeIndexer()
    indexer.build_index([
        {"content": "def calculate_sum(a, b): return a + b"}
    ])

    with pytest.raises(ValueError):
        indexer.search("calculate sum", top_k=0)