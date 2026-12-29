from src.tools.code_analyzer import analyze_python_file


def test_analyze_function_and_class_counts():
    code = """
class Calculator:
    def add(self, a, b):
        return a + b

def multiply(a, b):
    return a * b
"""

    result = analyze_python_file(code)

    assert result["function_count"] == 2
    assert result["class_count"] == 1


def test_analyze_function_names():
    code = """
def calculate_sum():
    return 10

def calculate_average():
    return 5
"""

    result = analyze_python_file(code)

    assert set(result["function_names"]) == {
        "calculate_sum",
        "calculate_average",
    }


def test_analyze_class_names():
    code = """
class Employee:
    pass

class Department:
    pass
"""

    result = analyze_python_file(code)

    assert set(result["class_names"]) == {
        "Employee",
        "Department",
    }


def test_analyze_total_lines():
    code = "def hello():\n    return 'Hello'"

    result = analyze_python_file(code)

    assert result["total_lines"] == 2


def test_analyze_empty_source():
    result = analyze_python_file("")

    assert result["total_lines"] == 0
    assert result["function_count"] == 0
    assert result["class_count"] == 0