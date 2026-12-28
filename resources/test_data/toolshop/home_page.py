"""Test data for the home page."""

from resources.types.toolshop.home_page import MockedProduct, MockedSearch

# Not in alphabetical order, so a shop that sorts or drops products is noticed.
MOCKED_SEARCH = MockedSearch(
    products=(
        MockedProduct(name="Moon Hammer"),
        MockedProduct(name="Anti-gravity Saw", in_stock=False),
        MockedProduct(name="Left-handed Wrench"),
    )
)
