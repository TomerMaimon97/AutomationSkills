"""Test data for the product page."""

from resources.test_data.toolshop.checkout_page import TOO_MANY
from resources.types.toolshop.home_page import MockedProduct
from resources.types.toolshop.product_page import MockedSpecification, TypedQuantity
from utilities.types.accessibility import Violation

ADDED_TO_CART = "Product added to shopping cart."
FAVORITE_REFUSED = "Unauthorized, can not add product to your favorite list."
OUT_OF_STOCK = "Out of stock"

MOCKED_ID = "mocked"
# TC-0224
MOCKED_SPECIFIED = MockedProduct(
    name="Moon Hammer",
    specifications=(
        MockedSpecification(name="Weight", value="450", unit="g"),
        MockedSpecification(name="Handle Material", value="Moon dust"),
        MockedSpecification(name="Warranty", value="7", unit="years"),
    ),
)
# TC-0225
MOCKED_ECO_FRIENDLY = MockedProduct(name="Moon Rake", is_eco_friendly=True)
MOCKED_ORDINARY = MockedProduct(name="Moon Saw")
# TC-0226
MOCKED_OUT_OF_STOCK = MockedProduct(name="Moon Wrench", in_stock=False)

# TC-0227: differs from every quantity below, so that keeping it is noticed.
OTHER_QUANTITY = 5
QUANTITY_CASES = (
    TypedQuantity(entered="", kept=1),
    TypedQuantity(entered="0", kept=1),
    TypedQuantity(entered="-3", kept=1),
    TypedQuantity(entered="1", kept=1),
    TypedQuantity(entered="99", kept=99),
    TypedQuantity(entered="100", kept=99, message=TOO_MANY),
)

# Reviewed defects of the shop. Each one needs its ID here and in the requirements.
KNOWN_VIOLATIONS = frozenset(
    {
        # HOME-DEFECT-04
        Violation(rule="label-content-name-mismatch", element="#language"),
        # PRODUCT-DEFECT-03: one link for each related product, however many there are.
        *(
            Violation(
                rule="target-size",
                element=f'.card:nth-child({number}) > .card-body > a[href="#"][large=""]',
            )
            for number in range(1, 10)
        ),
    }
)
