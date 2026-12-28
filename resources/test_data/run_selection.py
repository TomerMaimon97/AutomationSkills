"""Made-up suites and test cases of the made-up shop."""

from resources.test_data.shop import SHOP
from src.shared.types.suite import Suite

FOLDER = "tests/ui"
SMOKE = Suite(description="Main paths", paths=(FOLDER,), markers="smoke")
SUITES = {
    "smoke": SMOKE,
    "contract": Suite(description="Not written yet", paths=("tests/contract",)),
    "load": Suite(description="Not offered here", paths=(FOLDER,)),
}
OFFERED = frozenset({"smoke", "contract"})
SHOP_TEST = f"{FOLDER}/{SHOP.site}/test_home_page.py::test_search"
TESTS = {"TC-0001": SHOP_TEST, "TC-0002": f"{FOLDER}/bakery/test_home_page.py::test_bread"}
