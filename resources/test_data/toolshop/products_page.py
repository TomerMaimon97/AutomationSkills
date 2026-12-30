"""Test data for the products API page."""

import re
from itertools import cycle
from pathlib import Path

from resources.types.attack import Injection
from resources.types.toolshop.products_page import HostileText
from utilities.integrations.pandas_utils.pandas_table import PandasTable

SEARCH_TEXT = "pliers"
MATCHING_NAME = re.compile(SEARCH_TEXT, re.IGNORECASE)
KNOWN_PRODUCT = "Combination Pliers"
MATCH_RULE = f"the product name contains '{SEARCH_TEXT}'"

TWO_WORD_TEXT = "combination pliers"
TWO_WORD_NAME = re.compile(TWO_WORD_TEXT, re.IGNORECASE)
TWO_WORD_RULE = f"the product name contains '{TWO_WORD_TEXT}'"
UNKNOWN_TEXT = "zzqxnomatch"

MARKUP = "<img src=x onerror=alert(1)>"
# Each one returns products or a server error if the API runs it as part of a query.
HOSTILE_TEXTS = PandasTable(
    Path(__file__).with_name("products_page_hostile_texts.csv"), HostileText
).rows()

# --- Penetration-test data -------------------------------------------------

# SQL injection strings, each tried through a different list parameter in turn. TC-0578.
_INJECTIONS = PandasTable(
    Path(__file__).with_name("products_page_injections.csv"), Injection
).rows()
INJECTION_PARAMS = ("q", "sort", "by_category_id", "page")
INJECTION_PROBES: tuple[tuple[str, dict[str, str]], ...] = tuple(
    (f"{param}: {case.name}", {param: case.text})
    for param, case in zip(cycle(INJECTION_PARAMS), _INJECTIONS, strict=False)
)

# A blind time-based injection for MariaDB, and a harmless search to compare it with. TC-0579.
SLEEP_SECONDS = 3
TIME_INJECTION = f"{SEARCH_TEXT}' AND SLEEP({SLEEP_SECONDS})-- -"
HARMLESS_SEARCH = SEARCH_TEXT
