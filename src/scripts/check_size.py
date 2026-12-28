"""Fail when a Python file or function is too long.

Ruff limits statements rather than lines, so this check covers line counts.
"""

import ast
import sys
from collections.abc import Sequence
from pathlib import Path

from resources.messages import ScriptMessage
from resources.names import ENCODING
from src.scripts.types.report import Report


class SizeChecker:
    """Checks Python files against the length limits."""

    warn_file_lines = 500
    max_file_lines = 700
    max_function_lines = 50

    def check(self, path: Path) -> Report:
        """Check one file."""
        report = Report()
        source = path.read_text(encoding=ENCODING)
        self._check_file_length(path, len(source.splitlines()), report)
        for node in ast.walk(ast.parse(source, filename=str(path))):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                self._check_function_length(path, node, report)
        return report

    def run(self, paths: Sequence[Path]) -> int:
        """Check several files, print the problems and return a process exit code."""
        reports = [self.check(path) for path in paths]
        for report in reports:
            for warning in report.warnings:
                print(ScriptMessage.WARNING.format(text=warning))
            for error in report.errors:
                print(ScriptMessage.ERROR.format(text=error))
        return 1 if any(report.errors for report in reports) else 0

    def _check_file_length(self, path: Path, lines: int, report: Report) -> None:
        if lines > self.max_file_lines:
            report.errors.append(
                ScriptMessage.FILE_TOO_LONG.format(
                    path=path, lines=lines, limit=self.max_file_lines
                )
            )
        elif lines > self.warn_file_lines:
            report.warnings.append(
                ScriptMessage.FILE_GETTING_LONG.format(
                    path=path, lines=lines, limit=self.warn_file_lines
                )
            )

    def _check_function_length(
        self, path: Path, node: ast.FunctionDef | ast.AsyncFunctionDef, report: Report
    ) -> None:
        lines = (node.end_lineno or node.lineno) - node.lineno + 1
        if lines > self.max_function_lines:
            report.errors.append(
                ScriptMessage.FUNCTION_TOO_LONG.format(
                    path=path,
                    line=node.lineno,
                    name=node.name,
                    lines=lines,
                    limit=self.max_function_lines,
                )
            )


if __name__ == "__main__":
    sys.exit(SizeChecker().run([Path(argument) for argument in sys.argv[1:]]))
