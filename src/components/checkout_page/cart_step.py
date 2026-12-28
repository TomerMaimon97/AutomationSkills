"""The first step of the checkout, with the cart."""

from dataclasses import dataclass, field

from resources.messages import Step
from resources.names import Key
from src.components.checkout_page.cart_line import CartLine
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class CartStep:
    """The products in the cart, the discounts and the total."""

    page: BrowserPage
    rows: Element = field(init=False)
    subtotal: Element = field(init=False)
    rental_discount: Element = field(init=False)
    eco_discount: Element = field(init=False)
    total: Element = field(init=False)
    empty_message: Element = field(init=False)
    proceed: Element = field(init=False)

    def __post_init__(self) -> None:
        self.rows = self.page.by_css("app-cart tr:has([data-test='product-title'])")
        self.subtotal = self.page.by_test_id("cart-subtotal")
        self.rental_discount = self.page.by_test_id("cart-discount")
        self.eco_discount = self.page.by_test_id("cart-eco-discount")
        self.total = self.page.by_test_id("cart-total")
        self.empty_message = self.page.by_css("app-cart p")
        self.proceed = self.page.by_test_id("proceed-1")

    def line(self, index: int = 0) -> CartLine:
        """Return one product, counted from 0."""
        return CartLine(self.rows.nth(index))

    def enter_quantity(self, quantity: str) -> None:
        """Change the quantity of the first product, and leave the field to save it."""
        with AllureReport.step(Step.ENTER_QUANTITY.format(quantity=quantity)):
            self.line().quantity.fill(quantity)
            self.page.press(Key.TAB)

    def remove_product(self) -> None:
        """Remove the first product with the mouse."""
        with AllureReport.step(Step.REMOVE_LINE):
            self.line().remove.click()
