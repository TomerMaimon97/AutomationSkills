"""The list of bugs."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.pages.base.record_list_page import RecordListPage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class BugListPage(RecordListPage):
    """Every bug, with a search and filters."""

    path: ClassVar[str] = "/bugs"
    create: Element = field(init=False)
    sources: Element = field(init=False)

    def __post_init__(self) -> None:
        RecordListPage.__post_init__(self)
        self.create = self.page.by_role("link", "Report a bug")
        self.sources = self.page.by_css("tbody td:nth-child(4)")
