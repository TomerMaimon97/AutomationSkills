"""Test data for the products API page."""

import re

SEARCH_TEXT = "pliers"
MATCHING_NAME = re.compile(SEARCH_TEXT, re.IGNORECASE)
KNOWN_PRODUCT = "Combination Pliers"
MATCH_RULE = f"the product name contains '{SEARCH_TEXT}'"
