"""Tests that the code keeps to the project's structure."""

import ast
import re
from collections import Counter
from pathlib import Path

from resources.messages import Check
from resources.names import (
    CODE_FOLDERS,
    DATACLASS,
    DATACLASS_HOMES,
    ENCODING,
    PACKAGE_FILE,
    PAGE_FILE,
    PYTHON_FILES,
    TEST_PREFIX,
    TESTCASE_MARK,
    TESTS_FOLDER,
    Folder,
    Marker,
    SiteName,
)
from utilities.verifications import ItemsVerifier, ValueVerifier

ROOT = Path(__file__).resolve().parents[2]


def code_files() -> list[Path]:
    """Return every Python file of the project, relative to its root."""
    return [
        path.relative_to(ROOT)
        for folder in CODE_FOLDERS
        for path in (ROOT / folder).rglob(PYTHON_FILES)
    ]


def defines_dataclass(path: Path) -> bool:
    """Return whether a file defines at least one dataclass."""
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    return any(
        DATACLASS in ast.unparse(decorator)
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
        for decorator in node.decorator_list
    )


def marks_by_test() -> dict[str, list[str]]:
    """Return the test case marks of every test of a site, by test."""
    return {
        f"{path.as_posix()}::{node.name}": [
            mark for mark in map(ast.unparse, node.decorator_list) if Marker.TESTCASE in mark
        ]
        for path in code_files()
        if path.parts[0] == TESTS_FOLDER and Folder.UNIT_TESTS not in path.parts
        for node in ast.walk(ast.parse((ROOT / path).read_text(encoding=ENCODING)))
        if isinstance(node, ast.FunctionDef) and node.name.startswith(TEST_PREFIX)
    }


def test_dataclasses_live_in_their_own_folders() -> None:
    with_dataclasses = [path for path in code_files() if defines_dataclass(path)]

    ValueVerifier(with_dataclasses).differs_from([])
    ValueVerifier(
        [path for path in with_dataclasses if DATACLASS_HOMES.isdisjoint(path.parts)]
    ).equals([])


def test_every_file_of_a_site_is_named_after_a_page() -> None:
    of_sites = [
        path
        for path in code_files()
        if path.parent.name in set(SiteName) and path.name != PACKAGE_FILE
    ]

    ValueVerifier(of_sites).differs_from([])
    ValueVerifier([path for path in of_sites if not re.fullmatch(PAGE_FILE, path.name)]).equals([])


def test_every_test_of_a_site_has_one_testcase_id() -> None:
    ItemsVerifier(marks_by_test().items()).all_match(
        lambda test: len(test[1]) == 1 and re.fullmatch(TESTCASE_MARK, test[1][0]) is not None,
        Check.ONE_TESTCASE,
    )


def test_no_testcase_id_is_used_twice() -> None:
    uses = Counter(mark for marks in marks_by_test().values() for mark in marks)

    ValueVerifier(uses).differs_from(Counter())
    ValueVerifier(
        [mark for mark, count in uses.items() if count > 1], Check.REPEATED_TESTCASES
    ).equals([])
