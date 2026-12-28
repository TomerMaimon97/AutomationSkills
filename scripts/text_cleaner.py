"""Makes text from this computer fit for the public site."""

import platform
import re
from pathlib import Path
from typing import Final

from scripts.case_scanner import ROOT
from utilities.integrations.allure_utils.allure_report import AllureReport

COLOURS: Final = re.compile(r"\x1b\[[0-9;]*m")
CONTROL_CHARACTERS: Final = re.compile(r"[^\S\n\t ]|[\x00-\x08\x0e-\x1f\x7f-\x9f]")


class TextCleaner:
    """Removes secrets, folders of this computer and its name."""

    def __init__(self, root: Path = ROOT, home: Path | None = None, computer: str = "") -> None:
        self._root = self._folder(root)
        self._home = self._folder(home or Path.home())
        self._computer = re.compile(
            rf"\b{re.escape(computer or platform.node() or 'localhost')}\b", re.IGNORECASE
        )

    def clean(self, text: str, longest: int) -> str:
        """Return the text without anything private, cut to this length."""
        # Before the cut, which could split a secret so that it is no longer recognised.
        text = AllureReport.hide_secrets_in_text(COLOURS.sub("", text))
        text = self._home.sub("~/", self._root.sub("", text))
        text = self._computer.sub("computer", text)
        return CONTROL_CHARACTERS.sub("", text).strip()[:longest].strip()

    @staticmethod
    def _folder(path: Path) -> re.Pattern[str]:
        """Match a folder however its slashes are written, such as doubled in JSON."""
        parts = [re.escape(part) for part in re.split(r"[\\/]+", str(path)) if part]
        return re.compile(r"[\\/]*" + r"[\\/]+".join(parts) + r"[\\/]*", re.IGNORECASE)
