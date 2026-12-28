"""Install the outsourced Claude skills at the commits that were reviewed.

They are not stored in this repository. ``resources/outsourced_skills.yaml``
lists them.
"""

import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import TypeAdapter

from resources.messages import ScriptMessage
from resources.names import ENCODING, FileName, Folder

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / Folder.OUTSOURCED_SKILLS
SOURCES_FILE = ROOT / Folder.RESOURCES / FileName.OUTSOURCED_SKILLS


@dataclass(frozen=True, slots=True, kw_only=True)
class Source:
    """Skills to copy from one repository at one commit."""

    url: str
    commit: str
    paths: tuple[str, ...]


def load_sources(path: Path = SOURCES_FILE) -> list[Source]:
    """Read the list of reviewed skills."""
    content = yaml.safe_load(path.read_text(encoding=ENCODING))
    return TypeAdapter(list[Source]).validate_python(content)


def _git(folder: Path, *arguments: str) -> None:
    subprocess.run(["git", *arguments], cwd=folder, check=True)  # noqa: S603, S607


def install(source: Source, target: Path) -> list[str]:
    """Copy a source's skills into the target folder and return their names."""
    names = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        checkout = Path(temporary)
        _git(checkout, "init", "--quiet")
        _git(checkout, "sparse-checkout", "set", *source.paths)
        _git(
            checkout, "fetch", "--quiet", "--depth=1", "--filter=blob:none",
            source.url, source.commit,
        )  # fmt: skip
        _git(checkout, "remote", "add", "origin", source.url)
        _git(checkout, "checkout", "--quiet", source.commit)
        for path in source.paths:
            skill = checkout / path
            destination = target / skill.name
            shutil.rmtree(destination, ignore_errors=True)
            shutil.copytree(skill, destination)
            shutil.copy2(checkout / FileName.LICENSE, destination / FileName.LICENSE)
            names.append(skill.name)
    return names


def main() -> None:
    """Install every outsourced skill."""
    with ThreadPoolExecutor() as pool:
        for names in pool.map(lambda source: install(source, TARGET), load_sources()):
            print(ScriptMessage.INSTALLED.format(names=", ".join(names)))


if __name__ == "__main__":
    main()
