"""The Toolshop contact page."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import ClassVar

from resources.messages import Step
from resources.types.toolshop.contact_page import ContactField, ContactMessage
from resources.types.toolshop.invoices_page import Guest
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.types.upload import Upload


@dataclass(slots=True)
class ContactPage(BasePage):
    """The form for a message to the shop. It asks only guests for a name and an email.

    For a customer, wait for the greeting first: until then the page may still show the
    form for guests.
    """

    path: ClassVar[str] = "/contact"
    greeting: Element = field(init=False)
    first_name: Element = field(init=False)
    last_name: Element = field(init=False)
    email: Element = field(init=False)
    subject: Element = field(init=False)
    text: Element = field(init=False)
    attachment: Element = field(init=False)
    submit: Element = field(init=False)
    errors: Element = field(init=False)
    refusal: Element = field(init=False)
    confirmation: Element = field(init=False)

    def __post_init__(self) -> None:
        content = self.page.by_css("app-contact")
        self.greeting = content.by_css("form .row.mb-3").first
        self.first_name = self.page.by_test_id("first-name")
        self.last_name = self.page.by_test_id("last-name")
        self.email = self.page.by_test_id("email")
        self.subject = self.page.by_test_id("subject")
        self.text = self.page.by_test_id("message")
        self.attachment = self.page.by_test_id("attachment")
        self.submit = self.page.by_test_id("contact-submit")
        # What the form itself finds wrong, one alert for each field.
        self.errors = content.by_css("form [role=alert]")
        # What the API finds wrong. It has no role.
        self.refusal = content.by_css(".alert-danger:not([role])")
        self.confirmation = content.by_css(".alert-success")

    def enter(self, fields: Mapping[ContactField, str]) -> None:
        """Enter these fields, and leave the others as they are."""
        for name, text in fields.items():
            with AllureReport.step(Step.ENTER_DETAIL.format(text=text, field=name)):
                match name:
                    case ContactField.FIRST_NAME:
                        self.first_name.fill(text)
                    case ContactField.LAST_NAME:
                        self.last_name.fill(text)
                    case ContactField.EMAIL:
                        self.email.fill(text)
                    case ContactField.SUBJECT:
                        self.subject.select(text)
                    case ContactField.TEXT:
                        self.text.fill(text)

    def enter_sender(self, guest: Guest) -> None:
        """Enter who sends the message, which only a guest has to."""
        with AllureReport.step(Step.ENTER_SENDER):
            self.first_name.fill(guest.first_name)
            self.last_name.fill(guest.last_name)
            self.email.fill(guest.email)

    def enter_message(self, message: ContactMessage) -> None:
        """Choose the subject and enter the text."""
        with AllureReport.step(Step.ENTER_MESSAGE):
            self.subject.select(message.subject)
            self.text.fill(message.text)

    def attach(self, file: Upload) -> None:
        """Choose a file to send with the message."""
        with AllureReport.step(Step.CHOOSE_FILE.format(name=file.name)):
            self.attachment.choose_file(file)

    def send(self) -> None:
        """Send the form as it is."""
        with AllureReport.step(Step.SEND_FORM):
            self.submit.click()
