from pathlib import Path

import pytest

from src.tools.repository_scanner import scan_repository, read_python_file


def test_scan_repository_finds_python_files(tmp_path):
    (tmp_path / "main.py").write_text("print('hello')")

    files = scan_repository(str(tmp_path))

    assert len(files) == 1
    assert files[0].name == "main.py"


def test_scan_repository_ignores_directories(tmp_path):
    ignored_dir = tmp_path / ".venv"
    ignored_dir.mkdir()

    (ignored_dir / "ignored.py").write_text("print('ignored')")

    (tmp_path / "main.py").write_text("print('hello')")

    files = scan_repository(str(tmp_path))

    assert len(files) == 1
    assert files[0].name == "main.py"


def test_scan_repository_rejects_invalid_path():
    with pytest.raises(ValueError):
        scan_repository("invalid_repository_path_12345")


def test_scan_repository_returns_sorted_files(tmp_path):
    (tmp_path / "zebra.py").write_text("")
    (tmp_path / "alpha.py").write_text("")

    files = scan_repository(str(tmp_path))

    assert [file.name for file in files] == [
        "alpha.py",
        "zebra.py",
    ]

def test_read_python_file_reads_source(tmp_path):
    file_path = tmp_path / "example.py"
    file_path.write_text("print('hello')", encoding="utf-8")

    content = read_python_file(file_path)

    assert content == "print('hello')"


def test_read_python_file_rejects_non_python_file(tmp_path):
    file_path = tmp_path / "example.txt"
    file_path.write_text("not python")

    with pytest.raises(ValueError):
        read_python_file(file_path)