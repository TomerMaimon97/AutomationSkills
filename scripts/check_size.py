"""Fail when a Python file or function is too long.

Ruff limits statements rather than lines, so this check covers line counts.
"""

import ast
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path

WARN_FILE_LINES = 500
MAX_FILE_LINES = 700
MAX_FUNCTION_LINES = 50


@dataclass(slots=True)
class Report:
    """Problems found in one or more files."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def check_file(path: Path) -> Report:
    """Check one Python file against the length limits."""
    report = Report()
    source = path.read_text(encoding="utf-8")
    line_count = len(source.splitlines())
    if line_count > MAX_FILE_LINES:
        report.errors.append(f"{path} has {line_count} lines (max {MAX_FILE_LINES})")
    elif line_count > WARN_FILE_LINES:
        report.warnings.append(f"{path} has {line_count} lines (aim for {WARN_FILE_LINES})")
    for node in ast.walk(ast.parse(source, filename=str(path))):
        if not isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        length = (node.end_lineno or node.lineno) - node.lineno + 1
        if length > MAX_FUNCTION_LINES:
            report.errors.append(
                f"{path}:{node.lineno} function '{node.name}' has {length} lines "
                f"(max {MAX_FUNCTION_LINES})"
            )
    return report


def main(arguments: Sequence[str]) -> int:
    """Check the given files and return a process exit code."""
    reports = [check_file(Path(argument)) for argument in arguments]
    for report in reports:
        for warning in report.warnings:
            print(f"warning: {warning}")
        for error in report.errors:
            print(f"error: {error}")
    return 1 if any(report.errors for report in reports) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
