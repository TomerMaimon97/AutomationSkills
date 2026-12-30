"""Tests for the file and function length check."""

from pathlib import Path

from resources.messages import ScriptMessage
from resources.names import ENCODING
from resources.test_data.source_code import (
    FUNCTION_LINE,
    FUNCTION_NAME,
    FUNCTION_START,
    MODULE_LINE,
    SAMPLE_FILE,
)
from src.scripts.check_size import SizeChecker
from utilities.verifications.verify import Verify

CHECKER = SizeChecker()


def function_of(lines: int) -> str:
    """Return source for a function that spans exactly this many lines."""
    return FUNCTION_START + FUNCTION_LINE * (lines - 1)


def write(folder: Path, text: str) -> Path:
    """Write a sample module and return its path."""
    path = folder / SAMPLE_FILE
    path.write_text(text, encoding=ENCODING)
    return path


def test_function_at_the_limit_passes(tmp_path: Path) -> None:
    """A function of exactly 50 lines is accepted."""
    report = CHECKER.check(write(tmp_path, function_of(50)))
    Verify.value((report.errors, report.warnings)).equals(([], []))


def test_function_over_the_limit_fails(tmp_path: Path) -> None:
    """A function of 51 lines is an error that names the function and the limit."""
    path = write(tmp_path, function_of(51))
    expected = ScriptMessage.FUNCTION_TOO_LONG.format(
        path=path, line=1, name=FUNCTION_NAME, lines=51, limit=50
    )

    Verify.value(CHECKER.check(path).errors).equals([expected])


def test_long_file_warns_then_fails(tmp_path: Path) -> None:
    """A file gets a warning above 500 lines, and an error above 700."""
    Verify.value(CHECKER.check(write(tmp_path, MODULE_LINE * 500)).warnings).equals([])
    Verify.value(len(CHECKER.check(write(tmp_path, MODULE_LINE * 501)).warnings)).equals(1)
    Verify.value(CHECKER.check(write(tmp_path, MODULE_LINE * 700)).errors).equals([])
    Verify.value(len(CHECKER.check(write(tmp_path, MODULE_LINE * 701)).errors)).equals(1)


def test_exit_code_reflects_errors_only(tmp_path: Path) -> None:
    """Only errors make the check fail, and warnings do not."""
    Verify.value(CHECKER.run([write(tmp_path, MODULE_LINE * 600)])).equals(0)
    Verify.value(CHECKER.run([write(tmp_path, function_of(51))])).equals(1)
