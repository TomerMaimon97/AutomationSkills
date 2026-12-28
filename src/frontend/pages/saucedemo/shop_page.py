"""What the SauceDemo pages behind the sign-in have in common."""

from dataclasses import dataclass, field

from resources.messages import Step
from resources.types.saucedemo.inventory_page import Product
from src.frontend.pages.base.base_page import BasePage
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class ShopPage(BasePage):
    """The header with the menu and the cart, and the products a page lists."""

    title: Element = field(init=False)
    menu_button: Element = field(init=False)
    log_out_link: Element = field(init=False)
    cart_link: Element = field(init=False)
    cart_number: Element = field(init=False)
    product_names: Element = field(init=False)
    product_prices: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.page.by_test_id("title")
        # The button has no test ID, and the picture inside it cannot be clicked.
        self.menu_button = self.page.by_css("#react-burger-menu-btn")
        self.log_out_link = self.page.by_test_id("logout-sidebar-link")
        self.cart_link = self.page.by_test_id("shopping-cart-link")
        self.cart_number = self.page.by_test_id("shopping-cart-badge")
        self.product_names = self.page.by_test_id("inventory-item-name")
        self.product_prices = self.page.by_test_id("inventory-item-price")

    def products(self) -> list[Product]:
        """Return the products on the page, in order, once there are any."""
        self.product_names.first.wait_for()
        pairs = zip(self.product_names.texts, self.product_prices.texts, strict=True)
        return [Product(name=name, price_text=price) for name, price in pairs]

    def remove_button(self, product: Product) -> Element:
        """Return the button that takes a product out of the cart."""
        return self.page.by_test_id(f"remove-{product.slug}")

    def remove(self, product: Product) -> None:
        """Take a product out of the cart."""
        with AllureReport.step(Step.DROP_PRODUCT.format(name=product.name)):
            self.remove_button(product).click()

    def open_cart(self) -> None:
        """Go to the cart through the header."""
        with AllureReport.step(Step.OPEN_CART):
            self.cart_link.click()

    def log_out(self) -> None:
        """Sign out through the menu."""
        with AllureReport.step(Step.LOG_OUT):
            self.menu_button.click()
            self.log_out_link.click()
