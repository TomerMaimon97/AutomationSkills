"""Finds which test automates which test case, without running any test."""

import ast
import re
from pathlib import Path
from typing import Final

from resources.names import (
    ENCODING,
    PYTHON_FILES,
    TEST_PREFIX,
    TESTCASE_MARK,
    TESTS_FOLDER,
    Folder,
    Marker,
)

ROOT: Final = Path(__file__).resolve().parents[2]


class CaseScanner:
    """Reads the test case markers of every test of a site."""

    def __init__(self, root: Path = ROOT) -> None:
        self._root = root

    def marks(self) -> dict[str, list[str]]:
        """Return the test case marks of every test, by test."""
        files = [path.relative_to(self._root) for path in self._files()]
        return {
            f"{path.as_posix()}::{node.name}": [
                mark
                for mark in [ast.unparse(decorator) for decorator in node.decorator_list]
                if Marker.TESTCASE in mark
            ]
            for path in files
            if Folder.UNIT_TESTS not in path.parts
            for node in ast.walk(ast.parse((self._root / path).read_text(encoding=ENCODING)))
            if isinstance(node, ast.FunctionDef) and node.name.startswith(TEST_PREFIX)
        }

    def tests(self) -> dict[str, str]:
        """Return the test that automates each test case, by test case ID."""
        return {
            match["id"]: test
            for test, marks in self.marks().items()
            for mark in marks
            if (match := re.fullmatch(TESTCASE_MARK, mark))
        }

    def _files(self) -> list[Path]:
        return sorted((self._root / TESTS_FOLDER).rglob(PYTHON_FILES))
