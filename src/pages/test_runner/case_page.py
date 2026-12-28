"""The page of one test case."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.pages.base.record_page import RecordPage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CasePage(RecordPage):
    """One test case, its history and its bugs."""

    path: ClassVar[str] = "/cases"
    bugs: Element = field(init=False)
    runs: Element = field(init=False)

    def __post_init__(self) -> None:
        RecordPage.__post_init__(self)
        self.bugs = self.page.by_css("a[href^='/bugs/']")
        self.runs = self.page.by_css("a[href^='/runs/']")
