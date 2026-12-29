from pathlib import Path


IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    "dist",
    "build",
}


def scan_repository(repository_path: str) -> list[Path]:
    """Find Python source files in a repository."""

    root = Path(repository_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Invalid repository directory.")

    python_files = []

    for file_path in root.rglob("*.py"):
        if any(
            part in IGNORED_DIRECTORIES
            for part in file_path.parts
        ):
            continue

        python_files.append(file_path)

    return sorted(python_files)

def read_python_file(file_path: Path) -> str:
    """Read Python source code from a file."""

    if not file_path.is_file():
        raise ValueError("Invalid Python file.")

    if file_path.suffix != ".py":
        raise ValueError("Only Python files are supported.")

    if file_path.stat().st_size > 200_000:
        raise ValueError("File is too large to read.")

    return file_path.read_text(encoding="utf-8")