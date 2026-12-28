"""Test data for the category pages."""

from resources.types.toolshop.home_page import MockedProduct, MockedSearch

# The names of main categories in addresses, which are the same in every environment.
HAND_TOOLS = "hand-tools"
POWER_TOOLS = "power-tools"
UNKNOWN_CATEGORY = "zzqxnomatch"

# TC-0221
MOCKED_ROUND_PRICE = MockedSearch(products=(MockedProduct(name="Moon Drill", price=46.5),))
ROUND_PRICE = "$46.50"
# TC-0222
MOCKED_EMPTY_LIST = MockedSearch(products=())
