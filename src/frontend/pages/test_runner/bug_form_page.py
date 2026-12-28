"""The form of a bug."""

from dataclasses import dataclass
from typing import ClassVar

from src.frontend.pages.base.record_form_page import RecordFormPage


@dataclass(slots=True)
class BugFormPage(RecordFormPage):
    """Reports a bug, or edits the one whose page led here."""

    path: ClassVar[str] = "/bugs/new"
