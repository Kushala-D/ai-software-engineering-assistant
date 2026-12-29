import ast


def parse_python_code(source_code: str) -> dict:
    """Extract classes and functions from Python source code."""

    try:
        tree = ast.parse(source_code)
    except SyntaxError as error:
        raise ValueError(f"Invalid Python syntax: {error}") from error

    parsed_data = {
        "functions": [],
        "classes": [],
    }

    for node in sorted(ast.walk(tree), key=lambda item: item.lineno if hasattr(item, "lineno") else 0):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            parsed_data["functions"].append({
                "name": node.name,
                "line": node.lineno,
                "args": [
                    argument.arg
                    for argument in node.args.args
                ],
                "is_async": isinstance(node, ast.AsyncFunctionDef),
            })

        elif isinstance(node, ast.ClassDef):
            parsed_data["classes"].append({
                "name": node.name,
                "line": node.lineno,
            })

    return parsed_data