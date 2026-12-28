"""The list of test cases."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.frontend.pages.base.record_list_page import RecordListPage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CaseListPage(RecordListPage):
    """Every test case, with a search and filters."""

    path: ClassVar[str] = "/cases"
    create: Element = field(init=False)

    def __post_init__(self) -> None:
        RecordListPage.__post_init__(self)
        self.create = self.page.by_role("link", "New case")
