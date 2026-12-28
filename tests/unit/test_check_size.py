"""Tests for the file and function length check."""

from pathlib import Path

from scripts.check_size import check_file, main


def function_of(lines: int) -> str:
    """Return source for a function that spans exactly this many lines."""
    return "def sample() -> None:\n" + "    pass\n" * (lines - 1)


def write(folder: Path, text: str) -> Path:
    """Write a sample module and return its path."""
    path = folder / "sample.py"
    path.write_text(text, encoding="utf-8")
    return path


def test_function_at_the_limit_passes(tmp_path: Path) -> None:
    report = check_file(write(tmp_path, function_of(50)))
    assert (report.errors, report.warnings) == ([], [])


def test_function_over_the_limit_fails(tmp_path: Path) -> None:
    report = check_file(write(tmp_path, function_of(51)))
    assert report.errors == [f"{tmp_path / 'sample.py'}:1 function 'sample' has 51 lines (max 50)"]


def test_long_file_warns_then_fails(tmp_path: Path) -> None:
    assert check_file(write(tmp_path, "x = 1\n" * 500)).warnings == []
    assert len(check_file(write(tmp_path, "x = 1\n" * 501)).warnings) == 1
    assert check_file(write(tmp_path, "x = 1\n" * 700)).errors == []
    assert len(check_file(write(tmp_path, "x = 1\n" * 701)).errors) == 1


def test_exit_code_reflects_errors_only(tmp_path: Path) -> None:
    assert main([str(write(tmp_path, "x = 1\n" * 600))]) == 0
    assert main([str(write(tmp_path, function_of(51)))]) == 1
