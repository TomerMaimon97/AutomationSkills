"""Tests that the code keeps to the project's structure."""

import ast
from pathlib import Path

from resources.names import CODE_FOLDERS, DATACLASS, DATACLASS_HOMES, ENCODING, PYTHON_FILES

ROOT = Path(__file__).resolve().parents[2]


def defines_dataclass(path: Path) -> bool:
    """Return whether a file defines at least one dataclass."""
    tree = ast.parse(path.read_text(encoding=ENCODING))
    return any(
        DATACLASS in ast.unparse(decorator)
        for node in ast.walk(tree)
        if isinstance(node, ast.ClassDef)
        for decorator in node.decorator_list
    )


def test_dataclasses_live_in_their_own_folders() -> None:
    files = [path for folder in CODE_FOLDERS for path in (ROOT / folder).rglob(PYTHON_FILES)]
    with_dataclasses = [path.relative_to(ROOT) for path in files if defines_dataclass(path)]

    assert with_dataclasses
    assert [path for path in with_dataclasses if DATACLASS_HOMES.isdisjoint(path.parts)] == []
