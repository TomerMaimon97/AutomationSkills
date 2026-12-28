"""Tests that the code keeps to the project's structure."""

import ast
import re
from pathlib import Path

from resources.names import (
    CODE_FOLDERS,
    DATACLASS,
    DATACLASS_HOMES,
    ENCODING,
    PACKAGE_FILE,
    PAGE_FILE,
    PYTHON_FILES,
    SiteName,
)
from utilities.verifications import ValueVerifier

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
