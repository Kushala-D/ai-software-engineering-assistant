from src.tools.code_parser import parse_python_code


def analyze_python_file(source_code: str) -> dict:
    """Generate a structural summary of Python source code."""

    parsed_data = parse_python_code(source_code)

    lines = source_code.splitlines()

    functions = parsed_data["functions"]
    classes = parsed_data["classes"]

    return {
        "total_lines": len(lines),
        "function_count": len(functions),
        "class_count": len(classes),
        "function_names": [
            function["name"]
            for function in functions
        ],
        "class_names": [
            class_info["name"]
            for class_info in classes
        ],
    }