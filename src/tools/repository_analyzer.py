from pathlib import Path

from src.tools.code_analyzer import analyze_python_file
from src.tools.repository_scanner import (
    read_python_file,
    scan_repository,
)


def analyze_repository(repository_path: str) -> dict:
    """Analyze the structure of all Python files in a repository."""

    root = Path(repository_path).resolve()
    python_files = scan_repository(repository_path)

    if not python_files:
        raise ValueError("No Python files found in repository.")

    file_summaries = []

    total_lines = 0
    total_functions = 0
    total_classes = 0

    for file_path in python_files:
        source_code = read_python_file(file_path)

        analysis = analyze_python_file(source_code)

        file_summaries.append({
            "file_path": str(file_path),
            "relative_path": file_path.relative_to(root).as_posix(),
            "function_count": analysis["function_count"],
            "class_count": analysis["class_count"],
            "function_names": analysis["function_names"],
            "class_names": analysis["class_names"],
        })

        total_lines += analysis["total_lines"]
        total_functions += analysis["function_count"]
        total_classes += analysis["class_count"]

    return {
        "file_count": len(python_files),
        "total_lines": total_lines,
        "total_functions": total_functions,
        "total_classes": total_classes,
        "files": file_summaries,
    }