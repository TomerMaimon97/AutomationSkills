"""The Toolshop invoices page."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.pages.base.base_page import BasePage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class InvoicesPage(BasePage):
    """The invoices of the signed-in customer."""

    path: ClassVar[str] = "/account/invoices"
    title: Element = field(init=False)
    rows: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.page.by_test_id("page-title")
        self.rows = self.page.by_css("app-invoices tbody tr")
