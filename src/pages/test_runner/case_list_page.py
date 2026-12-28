"""The list of test cases."""

from dataclasses import dataclass
from typing import ClassVar

from src.pages.base.record_list_page import RecordListPage


@dataclass(slots=True)
class CaseListPage(RecordListPage):
    """Every test case, with a search and filters."""

    path: ClassVar[str] = "/cases"
