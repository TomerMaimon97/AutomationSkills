"""Tests for the installer of outsourced skills."""

import subprocess
from pathlib import Path

import pytest

from scripts.install_skills import Source, install


def git(folder: Path, *arguments: str) -> str:
    """Run Git in a folder and return its output."""
    command = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *arguments]
    return subprocess.run(  # noqa: S603 - fixed command, test data only
        command, cwd=folder, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def source(tmp_path: Path) -> Source:
    """Create a repository whose first commit is pinned and later changed."""
    repository = tmp_path / "upstream"
    skill = repository / "skills" / "sample"
    skill.mkdir(parents=True)
    git(repository, "init", "-q")
    git(repository, "config", "uploadpack.allowAnySHA1InWant", "true")
    (skill / "SKILL.md").write_text("reviewed", encoding="utf-8")
    (repository / "LICENSE").write_text("terms", encoding="utf-8")
    git(repository, "add", "-A")
    git(repository, "commit", "-qm", "reviewed")
    commit = git(repository, "rev-parse", "HEAD")
    (skill / "SKILL.md").write_text("not reviewed", encoding="utf-8")
    git(repository, "commit", "-qam", "later change")
    return Source(repository.as_uri(), commit, ("skills/sample",))


def test_installs_the_pinned_version_with_its_licence(source: Source, tmp_path: Path) -> None:
    target = tmp_path / "installed"

    assert install(source, target) == ["sample"]

    assert (target / "sample" / "SKILL.md").read_text(encoding="utf-8") == "reviewed"
    assert (target / "sample" / "LICENSE").read_text(encoding="utf-8") == "terms"


def test_replaces_an_older_copy_completely(source: Source, tmp_path: Path) -> None:
    stale = tmp_path / "installed" / "sample" / "old.md"
    stale.parent.mkdir(parents=True)
    stale.write_text("old", encoding="utf-8")

    install(source, tmp_path / "installed")

    assert not stale.exists()
