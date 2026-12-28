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
    DEFECT_ENTRY,
    ENCODING,
    PACKAGE_FILE,
    PAGE_FILE,
    PYTHON_FILES,
    REQUIREMENTS_FILES,
    TESTCASE_MARK,
    Defect,
    SiteName,
)
from scripts.case_scanner import CaseScanner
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
    ItemsVerifier(CaseScanner().marks().items()).all_match(
        lambda test: len(test[1]) == 1 and re.fullmatch(TESTCASE_MARK, test[1][0]) is not None,
        Check.ONE_TESTCASE,
    )


def test_no_testcase_id_is_used_twice() -> None:
    uses = Counter(mark for marks in CaseScanner().marks().values() for mark in marks)

    ValueVerifier(uses).differs_from(Counter())
    ValueVerifier(
        [mark for mark, count in uses.items() if count > 1], Check.REPEATED_TESTCASES
    ).equals([])


def test_every_known_defect_is_described() -> None:
    described = {
        defect
        for path in ROOT.glob(REQUIREMENTS_FILES)
        for defect in re.findall(DEFECT_ENTRY, path.read_text(encoding=ENCODING), re.MULTILINE)
    }

    ValueVerifier(set(Defect) - described, Check.UNDOCUMENTED_DEFECTS).equals(set())
