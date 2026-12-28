"""The page of one bug."""

from dataclasses import dataclass
from typing import ClassVar

from src.pages.base.record_page import RecordPage


@dataclass(slots=True)
class BugPage(RecordPage):
    """One bug and its history."""

    path: ClassVar[str] = "/bugs"
