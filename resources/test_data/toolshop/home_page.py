"""Test data for the home page."""

from decimal import Decimal
from pathlib import Path

from resources.test_data.toolshop.products_page import MARKUP
from resources.types.toolshop.home_page import PAGE_SIZE, MockedProduct, MockedSearch
from resources.types.toolshop.products_page import FilterCombination, PriceRange, ProductFilter
from utilities.integrations.pandas_utils.pandas_table import PandasTable
from utilities.types.accessibility import Violation
from utilities.types.json import Json

NO_RESULTS = "There are no products found."
SERVER_ERROR: Json = {"message": "Server Error"}

# What the shop asks for when it opens. Products of the admin tests cost more than this.
STARTING_PRICES = PriceRange(lowest=Decimal(1), highest=Decimal(100))
STARTING_FILTER = ProductFilter(prices=STARTING_PRICES)
# TC-0212: the attribute in which a handle of the price slider gives its value.
SLIDER_VALUE = "aria-valuenow"
# TC-0204. With the shop's starting data, each of these filters removes something.
# In the eco-friendly row, two categories have such products, and only hammers are left out for it.
FILTER_COMBINATIONS = PandasTable(
    Path(__file__).with_name("home_page_filter_combinations.csv"), FilterCombination
).rows()

# Not in alphabetical order, so a shop that sorts or drops products is noticed.
MOCKED_SEARCH = MockedSearch(
    products=(
        MockedProduct(name="Moon Hammer"),
        MockedProduct(name="Anti-gravity Saw", in_stock=False),
        MockedProduct(name="Left-handed Wrench"),
    )
)
MOCKED_MARKUP = MockedSearch(products=(MockedProduct(name=MARKUP),))
# TC-0208: three full pages.
MOCKED_PAGES = tuple(
    MockedSearch(
        products=tuple(
            MockedProduct(name=f"Moon Hammer {page}-{number}") for number in range(1, PAGE_SIZE + 1)
        ),
        page=page,
        last_page=3,
    )
    for page in (1, 2, 3)
)
# TC-0210, TC-0211: the answer that comes too late.
MOCKED_LATE_LIST = MockedSearch(products=(MockedProduct(name="Late Drill"),))

# Reviewed defects of the shop. Each one needs its ID here and in the requirements.
KNOWN_VIOLATIONS = frozenset(
    {
        # HOME-DEFECT-04
        Violation(rule="label-content-name-mismatch", element="#language"),
        # HOME-DEFECT-05
        Violation(rule="list", element=".checkbox:nth-child(2) > ul"),
        Violation(rule="list", element=".checkbox:nth-child(3) > ul"),
        Violation(rule="list", element=".checkbox:nth-child(4) > ul"),
    }
)
