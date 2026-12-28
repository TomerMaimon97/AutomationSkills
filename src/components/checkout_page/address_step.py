"""The third step of the checkout, with the billing address."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from resources.messages import Step
from resources.types.toolshop.checkout_page import AddressField, BillingAddress
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class AddressStep:
    """The address form.

    Shortly after the postcode or house number changes, the page looks the address up and
    replaces the street, city and state. It can do that twice.
    """

    page: BrowserPage
    fields: dict[AddressField, Element] = field(init=False)
    proceed: Element = field(init=False)

    def __post_init__(self) -> None:
        self.fields = {name: self.page.by_test_id(name) for name in AddressField}
        self.proceed = self.page.by_test_id("proceed-3")

    def enter(self, address: Mapping[AddressField, str]) -> None:
        """Enter these fields, and leave the others as they are."""
        with AllureReport.step(Step.ENTER_ADDRESS):
            for name, text in address.items():
                if name is AddressField.COUNTRY:
                    self.fields[name].select(text)
                else:
                    self.fields[name].fill(text)

    def look_up(self, address: BillingAddress) -> None:
        """Enter only the country, postcode and house number, so that the page finds the rest."""
        looked_up = (AddressField.COUNTRY, AddressField.POSTCODE, AddressField.HOUSE_NUMBER)
        self.enter({name: address.fields[name] for name in looked_up})
