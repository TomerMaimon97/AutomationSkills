"""The one way for tests to reach the SauceDemo pages."""

from dataclasses import dataclass, field

from src.pages.saucedemo.cart_page import CartPage
from src.pages.saucedemo.checkout_complete_page import CheckoutCompletePage
from src.pages.saucedemo.checkout_details_page import CheckoutDetailsPage
from src.pages.saucedemo.checkout_overview_page import CheckoutOverviewPage
from src.pages.saucedemo.inventory_page import InventoryPage
from src.pages.saucedemo.login_page import LoginPage
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class SauceDemoPagesManager:
    """Constructs the pages of SauceDemo, which share one browser tab. None is opened yet."""

    page: BrowserPage
    login: LoginPage = field(init=False)
    inventory: InventoryPage = field(init=False)
    cart: CartPage = field(init=False)
    checkout_details: CheckoutDetailsPage = field(init=False)
    checkout_overview: CheckoutOverviewPage = field(init=False)
    checkout_complete: CheckoutCompletePage = field(init=False)

    def __post_init__(self) -> None:
        self.login = LoginPage(self.page)
        self.inventory = InventoryPage(self.page)
        self.cart = CartPage(self.page)
        self.checkout_details = CheckoutDetailsPage(self.page)
        self.checkout_overview = CheckoutOverviewPage(self.page)
        self.checkout_complete = CheckoutCompletePage(self.page)
