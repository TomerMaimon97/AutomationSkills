"""The Toolshop messages page."""

from dataclasses import dataclass, field
from typing import ClassVar

from src.pages.base.base_page import BasePage
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class MessagesPage(BasePage):
    """The messages that the signed-in customer sent. Each column holds one value per message."""

    path: ClassVar[str] = "/account/messages"
    rows: Element = field(init=False)
    subjects: Element = field(init=False)
    texts: Element = field(init=False)
    statuses: Element = field(init=False)

    def __post_init__(self) -> None:
        self.rows = self.page.by_css("app-messages tbody tr")
        self.subjects = self.rows.by_css("td:nth-child(1)")
        self.texts = self.rows.by_css("td:nth-child(2)")
        self.statuses = self.rows.by_css("td:nth-child(3)")
