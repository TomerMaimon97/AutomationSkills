"""The Toolshop checkout page."""

from dataclasses import dataclass, field
from decimal import Decimal
from typing import ClassVar

from resources.messages import Step
from resources.names import StorageKey
from resources.types.toolshop.checkout_page import BillingAddress
from resources.types.toolshop.invoices_page import Guest
from src.components.checkout_page.address_step import AddressStep
from src.components.checkout_page.cart_step import CartStep
from src.components.checkout_page.payment_step import PaymentStep
from src.components.checkout_page.sign_in_step import SignInStep
from src.components.header import Header
from src.components.money import Money
from src.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CheckoutPage(BasePage):
    """The four steps from the cart to the order. Only one of them shows at a time."""

    path: ClassVar[str] = "/checkout"
    header: Header = field(init=False)
    cart: CartStep = field(init=False)
    sign_in: SignInStep = field(init=False)
    address: AddressStep = field(init=False)
    payment: PaymentStep = field(init=False)
    cart_link: Element = field(init=False)
    messages: Element = field(init=False)

    def __post_init__(self) -> None:
        self.header = Header(self.page)
        self.cart = CartStep(self.page)
        self.sign_in = SignInStep(self.page)
        self.address = AddressStep(self.page)
        self.payment = PaymentStep(self.page)
        self.cart_link = self.page.by_css("aw-wizard-navigation-bar li").first.by_css("a")
        self.messages = self.page.by_css("#toast-container [role=alert]")

    def open_with(self, cart_id: str) -> None:
        """Open the page with a cart that was filled through the API."""
        with AllureReport.step(Step.OPEN_CART):
            # Storage belongs to a site, so the site must be open first.
            self.open()
            self.page.store_for_tab(StorageKey.CART, cart_id)
            self.open()
            self.cart.total.wait_for()

    def amount(self, shown: Element) -> Decimal:
        """Return an amount of the cart as it shows right now, or 0 when it is not shown."""
        return sum((Money.read(text) for text in shown.texts), Decimal(0))

    def go_to_guest_form(self) -> None:
        """Continue from the cart step to the guest form."""
        self.cart.proceed.click()
        self.sign_in.guest_tab.click()

    def go_to_address(self, guest: Guest) -> None:
        """Continue from the cart step to the address step as a guest."""
        self.go_to_guest_form()
        self.sign_in.continue_as(guest)
        self.sign_in.proceed_as_guest.click()

    def go_to_payment(self, guest: Guest, address: BillingAddress) -> None:
        """Continue from the cart step to the payment step as a guest."""
        self.go_to_address(guest)
        self.address.look_up(address)
        self.address.proceed.click()
