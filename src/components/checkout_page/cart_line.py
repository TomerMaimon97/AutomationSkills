"""One product in the cart step of the checkout."""

from dataclasses import dataclass, field
from decimal import Decimal

from src.components.money import Money
from utilities.integrations.playwright_utils.playwright_element import Element


@dataclass(slots=True)
class CartLine:
    """A row of the cart, with its product."""

    row: Element
    title: Element = field(init=False)
    quantity: Element = field(init=False)
    prices: Element = field(init=False)
    remove: Element = field(init=False)

    def __post_init__(self) -> None:
        self.title = self.row.by_test_id("product-title")
        self.quantity = self.row.by_test_id("product-quantity")
        # The unit price, then the line total. Each is followed by its reduced one, if any.
        self.prices = self.row.by_css("[data-test$='-price']")
        # It has no test ID, name or role (see CHECKOUT-DEFECT-10), and is the only link here.
        self.remove = self.row.by_css("a")

    @property
    def amounts(self) -> list[Decimal]:
        """The amounts shown right now, in the order of ``prices``."""
        return [Money.read(text) for text in self.prices.texts]
