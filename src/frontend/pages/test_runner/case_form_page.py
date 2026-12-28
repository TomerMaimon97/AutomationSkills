"""The form of a test case."""

from dataclasses import dataclass
from typing import ClassVar

from src.frontend.pages.base.record_form_page import RecordFormPage


@dataclass(slots=True)
class CaseFormPage(RecordFormPage):
    """Creates a test case, or edits the one whose page led here."""

    path: ClassVar[str] = "/cases/new"
