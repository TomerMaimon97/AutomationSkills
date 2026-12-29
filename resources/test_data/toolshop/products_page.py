"""Test data for the products API page."""

import re
from pathlib import Path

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
