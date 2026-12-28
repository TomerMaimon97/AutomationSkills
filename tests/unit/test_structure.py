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
    ERROR_SUFFIX,
    PACKAGE_FILE,
    PAGE_FILE,
    PYTHON_FILES,
    REQUIREMENTS_FILES,
    SHARED_FILE_HOMES,
    TESTCASE_MARK,
    VERIFICATION_MANAGER,
    VERIFICATIONS,
    Defect,
    SiteName,
)
from scripts.case_scanner import CaseScanner
from utilities.verifications.verify import Verify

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


def classes(path: Path) -> list[str]:
    """Return the classes of a file. Exceptions may stay with the class that raises them."""
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    return [
        node.name
        for node in tree.body
        if isinstance(node, ast.ClassDef) and not node.name.endswith(ERROR_SUFFIX)
    ]


def imports_a_verifier(path: Path) -> bool:
    """Return whether a file imports from the verifications without their manager."""
    tree = ast.parse((ROOT / path).read_text(encoding=ENCODING))
    modules = [
        name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import | ast.ImportFrom)
        for name in (
            [node.module or ""]
            if isinstance(node, ast.ImportFrom)
            else [alias.name for alias in node.names]
        )
    ]
    return any(name.startswith(VERIFICATIONS) and name != VERIFICATION_MANAGER for name in modules)


def test_dataclasses_live_in_their_own_folders() -> None:
    with_dataclasses = [path for path in code_files() if defines_dataclass(path)]

    Verify.value(with_dataclasses).differs_from([])
    Verify.value(
        [path for path in with_dataclasses if DATACLASS_HOMES.isdisjoint(path.parts)]
    ).equals([])


def test_every_class_has_its_own_file() -> None:
    files = [path for path in code_files() if SHARED_FILE_HOMES.isdisjoint(path.parts)]

    Verify.value(files).differs_from([])
    Verify.value([path for path in files if len(classes(path)) > 1], Check.CROWDED_FILES).equals([])


def test_verifiers_are_used_only_through_their_manager() -> None:
    package = Path(*VERIFICATIONS.split("."))
    users = [path for path in code_files() if not path.is_relative_to(package)]

    Verify.value(users).differs_from([])
    Verify.value(
        [path for path in users if imports_a_verifier(path)], Check.DIRECT_VERIFIERS
    ).equals([])


def test_every_file_of_a_site_is_named_after_a_page() -> None:
    of_sites = [
        path
        for path in code_files()
        if path.parent.name in set(SiteName) and path.name != PACKAGE_FILE
    ]

    Verify.value(of_sites).differs_from([])
    Verify.value([path for path in of_sites if not re.fullmatch(PAGE_FILE, path.name)]).equals([])


def test_every_test_of_a_site_has_one_testcase_id() -> None:
    Verify.items(CaseScanner().marks().items()).all_match(
        lambda test: len(test[1]) == 1 and re.fullmatch(TESTCASE_MARK, test[1][0]) is not None,
        Check.ONE_TESTCASE,
    )


def test_no_testcase_id_is_used_twice() -> None:
    uses = Counter(mark for marks in CaseScanner().marks().values() for mark in marks)

    Verify.value(uses).differs_from(Counter())
    Verify.value(
        [mark for mark, count in uses.items() if count > 1], Check.REPEATED_TESTCASES
    ).equals([])


def test_every_known_defect_is_described() -> None:
    described = {
        defect
        for path in ROOT.glob(REQUIREMENTS_FILES)
        for defect in re.findall(DEFECT_ENTRY, path.read_text(encoding=ENCODING), re.MULTILINE)
    }

    Verify.value(set(Defect) - described, Check.UNDOCUMENTED_DEFECTS).equals(set())
