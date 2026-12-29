import pytest

from src.tools.code_parser import parse_python_code


def test_parse_python_code_extracts_function():
    code = """
def calculate(a, b):
    return a + b
"""

    result = parse_python_code(code)

    assert len(result["functions"]) == 1
    assert result["functions"][0]["name"] == "calculate"
    assert result["functions"][0]["args"] == ["a", "b"]


def test_parse_python_code_extracts_class():
    code = """
class Calculator:
    pass
"""

    result = parse_python_code(code)

    assert len(result["classes"]) == 1
    assert result["classes"][0]["name"] == "Calculator"


def test_parse_python_code_detects_async_function():
    code = """
async def fetch_data(url):
    pass
"""

    result = parse_python_code(code)

    assert result["functions"][0]["is_async"] is True


def test_parse_python_code_rejects_invalid_syntax():
    code = "def broken(:"

    with pytest.raises(ValueError):
        parse_python_code(code)


def test_parse_python_code_handles_empty_file():
    result = parse_python_code("")

    assert result == {
        "functions": [],
        "classes": [],
    }

def test_parse_python_code_preserves_source_order():
    code = """
def first():
    pass

def second():
    pass

def third():
    pass
"""

    result = parse_python_code(code)

    assert [
        function["name"]
        for function in result["functions"]
    ] == ["first", "second", "third"]