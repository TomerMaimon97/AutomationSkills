"""The header that every Toolshop page has."""

from dataclasses import dataclass, field

from resources.messages import Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class Header:
    """The main menu, with the link to the cart. An empty cart has no link.

    The account menu shows the name of the signed-in customer.
    """

    page: BrowserPage
    cart_link: Element = field(init=False)
    cart_badge: Element = field(init=False)
    account_menu: Element = field(init=False)
    invoices_link: Element = field(init=False)
    categories_menu: Element = field(init=False)

    def __post_init__(self) -> None:
        self.cart_link = self.page.by_test_id("nav-cart")
        self.cart_badge = self.page.by_test_id("cart-quantity")
        self.account_menu = self.page.by_test_id("nav-menu")
        self.invoices_link = self.page.by_test_id("nav-my-invoices")
        self.categories_menu = self.page.by_test_id("nav-categories")

    def open_category(self, slug: str) -> None:
        """Choose a main category in the menu, by its name in addresses."""
        with AllureReport.step(Step.CHOOSE_CATEGORY.format(slug=slug)):
            self.categories_menu.click()
            self.page.by_test_id(f"nav-{slug}").click()

    def open_invoices(self) -> None:
        """Go to the invoices of the signed-in customer."""
        with AllureReport.step(Step.OPEN_INVOICES):
            self.account_menu.click()
            self.invoices_link.click()
