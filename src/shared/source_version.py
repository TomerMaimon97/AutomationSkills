"""Which version of this project is running."""

import subprocess
from pathlib import Path
from typing import Final

ROOT: Final = Path(__file__).resolve().parents[2]


class SourceVersion:
    """Asks Git for the current commit."""

    def __init__(self, root: Path = ROOT) -> None:
        self._root = root

    def current(self) -> str | None:
        """Return the commit, ending in "-dirty" when there are changes that it lacks."""
        command = ["git", "describe", "--always", "--dirty", "--abbrev=40", "--exclude=*"]
        try:
            answer = subprocess.run(  # noqa: S603 - fixed arguments
                command, cwd=self._root, capture_output=True, text=True, check=True
            )
        except (OSError, subprocess.CalledProcessError):
            return None
        return answer.stdout.strip()
