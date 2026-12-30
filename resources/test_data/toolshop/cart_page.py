"""Test data for carts."""

from decimal import Decimal
from pathlib import Path

from resources.messages import Failure
from resources.types.toolshop.cart_page import (
    Basket,
    BasketLine,
    BasketRow,
    InvalidQuantity,
    Location,
)
from resources.types.toolshop.products_page import ProductKind
from utilities.integrations.pandas_utils.pandas_table import PandasTable
from utilities.types.json import Json

AMSTERDAM = Location(lat=52.37, lng=4.9)
TEXT_LOCATION = Location(lat="north", lng="east")
# Well formed, but no product has it.
UNKNOWN_PRODUCT_ID = "0" * 26
RENTAL_PERCENTAGE = Decimal(15)
# The API reads text such as "3" as a number.
INVALID_QUANTITIES = PandasTable(
    Path(__file__).with_name("cart_page_invalid_quantities.csv"), InvalidQuantity
).rows()


class BasketTable:
    """The baskets of the tests. Each row names the test cases that use it."""

    def __init__(self) -> None:
        path = Path(__file__).with_name("cart_page_baskets.csv")
        self._rows = PandasTable(path, BasketRow).rows()

    def named(self, name: str) -> Basket:
        """Return one basket, for tests that need no other."""
        (row,) = (row for row in self._rows if row.name == name)
        return self._basket(row)

    def testcases(self) -> set[str]:
        """Return the IDs of all test cases that the table names."""
        return {testcase for row in self._rows for testcase in row.testcases}

    def used_by(self, testcase: str) -> tuple[Basket, ...]:
        """Return the baskets of a test case, or fail: pytest skips a test without any."""
        baskets = tuple(self._basket(row) for row in self._rows if testcase in row.testcases)
        if not baskets:
            raise LookupError(Failure.UNUSED_TABLE.format(id=testcase))
        return baskets

    @staticmethod
    def _basket(row: BasketRow) -> Basket:
        lines = (line.split(":") for line in row.lines)
        return Basket(
            name=row.name,
            lines=tuple(
                BasketLine(kind=ProductKind(kind), quantity=int(quantity))
                for kind, quantity in lines
            ),
            location=AMSTERDAM if row.is_located else None,
            has_rental_discount=row.has_rental_discount,
            has_eco_discount=row.has_eco_discount,
        )


_BASKETS = BasketTable()
RENTAL_WITH_ORDINARY = _BASKETS.named("rental with an ordinary product")
ORDINARY_ONLY = _BASKETS.named("two ordinary products")
LOCATED_RENTAL_WITH_ORDINARY = _BASKETS.named("rental with an ordinary product and a location")

MIXED_BASKETS = _BASKETS.used_by("TC-0107")
ORDER_BASKETS = _BASKETS.used_by("TC-0109")
LOCATED_BASKETS = _BASKETS.used_by("TC-0112")
SHOWN_BASKETS = _BASKETS.used_by("TC-0113")

# A product added with a tiny price and a large discount, which the server must ignore. TC-0582.
TAMPERED_PRICE_FIELDS: dict[str, Json] = {"price": "0.01", "discount_percentage": 99}
