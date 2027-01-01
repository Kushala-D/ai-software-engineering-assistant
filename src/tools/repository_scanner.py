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

    import os

    root = Path(repository_path).resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError("Invalid repository directory.")

    python_files = []

    for current_root, directories, filenames in os.walk(root):

        # Skip unnecessary directories before scanning them.
        directories[:] = [
            directory
            for directory in directories
            if directory not in IGNORED_DIRECTORIES
        ]

        for filename in filenames:
            if filename.endswith(".py"):
                python_files.append(
                    Path(current_root) / filename
                )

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