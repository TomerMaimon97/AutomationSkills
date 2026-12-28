"""Install the outsourced Claude skills at the commits that were reviewed.

They are not stored in this repository. ``resources/outsourced_skills.yaml``
lists them.
"""

import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml
from pydantic import TypeAdapter

from resources.messages import ScriptMessage
from resources.names import ENCODING, FileName, Folder
from src.scripts.types.source import Source

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / Folder.OUTSOURCED_SKILLS
SOURCES_FILE = ROOT / Folder.RESOURCES / FileName.OUTSOURCED_SKILLS


class SkillInstaller:
    """Copies reviewed skills from their repositories into a folder."""

    def __init__(self, target: Path = TARGET, sources_file: Path = SOURCES_FILE) -> None:
        self._target = target
        self._sources_file = sources_file

    def sources(self) -> list[Source]:
        """Read the list of reviewed skills."""
        content = yaml.safe_load(self._sources_file.read_text(encoding=ENCODING))
        return TypeAdapter(list[Source]).validate_python(content)

    def install(self, source: Source) -> list[str]:
        """Install the skills of one source and return their names."""
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
            checkout = Path(temporary)
            self._check_out(source, checkout)
            return [self._copy(checkout, checkout / path) for path in source.paths]

    def install_all(self) -> None:
        """Install every listed skill."""
        with ThreadPoolExecutor() as pool:
            for names in pool.map(self.install, self.sources()):
                print(ScriptMessage.INSTALLED.format(names=", ".join(names)))

    def _check_out(self, source: Source, folder: Path) -> None:
        self._git(folder, "init", "--quiet")
        self._git(folder, "sparse-checkout", "set", *source.paths)
        self._git(
            folder, "fetch", "--quiet", "--depth=1", "--filter=blob:none",
            source.url, source.commit,
        )  # fmt: skip
        self._git(folder, "remote", "add", "origin", source.url)
        self._git(folder, "checkout", "--quiet", source.commit)

    def _copy(self, checkout: Path, skill: Path) -> str:
        destination = self._target / skill.name
        shutil.rmtree(destination, ignore_errors=True)
        shutil.copytree(skill, destination)
        shutil.copy2(checkout / FileName.LICENSE, destination / FileName.LICENSE)
        return skill.name

    @staticmethod
    def _git(folder: Path, *arguments: str) -> None:
        subprocess.run(["git", *arguments], cwd=folder, check=True)  # noqa: S603, S607


if __name__ == "__main__":
    SkillInstaller().install_all()
