"""Tests for the installer of outsourced skills."""

import re
import subprocess
from pathlib import Path

import pytest

from resources.messages import Check
from resources.names import ENCODING, FileName
from resources.test_data.skills import (
    LICENSE_TEXT,
    REVIEWED_TEXT,
    SKILL_FILE,
    SKILL_NAME,
    SKILL_PATH,
    STALE_FILE,
    UNREVIEWED_TEXT,
)
from src.scripts.install_skills import SkillInstaller
from src.scripts.types.source import Source
from utilities.verifications.verify import Verify

FULL_COMMIT = re.compile(r"\A[0-9a-f]{40}\Z")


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
    skill = repository / SKILL_PATH
    skill.mkdir(parents=True)
    git(repository, "init", "-q")
    git(repository, "config", "uploadpack.allowAnySHA1InWant", "true")
    (skill / SKILL_FILE).write_text(REVIEWED_TEXT, encoding=ENCODING)
    (repository / FileName.LICENSE).write_text(LICENSE_TEXT, encoding=ENCODING)
    git(repository, "add", "-A")
    git(repository, "commit", "-qm", REVIEWED_TEXT)
    commit = git(repository, "rev-parse", "HEAD")
    (skill / SKILL_FILE).write_text(UNREVIEWED_TEXT, encoding=ENCODING)
    git(repository, "commit", "-qam", UNREVIEWED_TEXT)
    return Source(url=repository.as_uri(), commit=commit, paths=(SKILL_PATH,))


@pytest.fixture
def target(tmp_path: Path) -> Path:
    """Return the folder to install into."""
    return tmp_path / "installed"


def test_installs_the_pinned_version_with_its_licence(source: Source, target: Path) -> None:
    """The reviewed version of a skill is installed with its licence, and not the newest one."""
    Verify.value(SkillInstaller(target).install(source)).equals([SKILL_NAME])

    installed = target / SKILL_NAME
    Verify.value((installed / SKILL_FILE).read_text(encoding=ENCODING)).equals(REVIEWED_TEXT)
    Verify.value((installed / FileName.LICENSE).read_text(encoding=ENCODING)).equals(LICENSE_TEXT)


def test_replaces_an_older_copy_completely(source: Source, target: Path) -> None:
    """Installing again removes files that are no longer part of the skill."""
    stale = target / SKILL_NAME / STALE_FILE
    stale.parent.mkdir(parents=True)
    stale.touch()

    SkillInstaller(target).install(source)

    Verify.value(stale.exists()).equals(False)


def test_every_listed_skill_is_pinned_to_a_full_commit() -> None:
    """Every skill that we list names one exact commit."""
    commits = [source.commit for source in SkillInstaller().sources()]

    Verify.items(commits).all_match(FULL_COMMIT, Check.PINNED)
