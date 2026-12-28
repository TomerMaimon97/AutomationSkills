"""Test data for the home page."""

from resources.test_data.toolshop.products_page import MARKUP
from resources.types.toolshop.home_page import MockedProduct, MockedSearch
from utilities.types.json import Json

NO_RESULTS = "There are no products found."
SERVER_ERROR: Json = {"message": "Server Error"}

# Not in alphabetical order, so a shop that sorts or drops products is noticed.
MOCKED_SEARCH = MockedSearch(
    products=(
        MockedProduct(name="Moon Hammer"),
        MockedProduct(name="Anti-gravity Saw", in_stock=False),
        MockedProduct(name="Left-handed Wrench"),
    )
)
MOCKED_MARKUP = MockedSearch(products=(MockedProduct(name=MARKUP),))
