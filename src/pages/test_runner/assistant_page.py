"""The detective on every page, whose chat has a bot and the AI assistant."""

from dataclasses import dataclass, field

from resources.messages import Step
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class AssistantPage(BasePage):
    """The owl and its chat. Open another page first."""

    button: Element = field(init=False)
    ai: Element = field(init=False)
    any_offer: Element = field(init=False)
    panel: Element = field(init=False)
    question: Element = field(init=False)
    submit: Element = field(init=False)
    answer: Element = field(init=False)
    links: Element = field(init=False)
    error: Element = field(init=False)
    try_again: Element = field(init=False)

    def __post_init__(self) -> None:
        self.button = self.page.by_role("button", "Ask Inspector Hoot")
        self.ai = self.page.by_role("radio", "AI", exact=True)
        self.any_offer = self.page.by_role("button", "Ask AI")
        self.panel = self.page.by_role("dialog")
        self.question = self.page.by_role("textbox", "Your question")
        self.submit = self.page.by_role("button", "Ask", exact=True)
        self.answer = self.page.by_css("dialog p.written")
        self.links = self.page.by_css("dialog p.written a")
        self.error = self.page.by_role("alert")
        self.try_again = self.page.by_role("button", "Try again")

    def open_ai(self) -> None:
        """Open the chat and choose the AI. The bot answers first."""
        with AllureReport.step(Step.OPEN_AI):
            self.button.click()
            self.ai.click()

    def open_for(self, test: str) -> None:
        """Open the AI for one failed test of the run on the page."""
        with AllureReport.step(Step.ASK_ABOUT.format(title=test)):
            self.page.by_role("button", f"Ask AI about {test}").click()

    def ask(self, ready_question: str) -> None:
        """Choose one of the ready-made questions."""
        with AllureReport.step(Step.ASK.format(question=ready_question)):
            self.page.by_role("button", ready_question).click()

    def type_question(self, text: str) -> None:
        """Ask a question of one's own."""
        with AllureReport.step(Step.ASK.format(question=text)):
            self.question.fill(text)
            self.submit.click()
