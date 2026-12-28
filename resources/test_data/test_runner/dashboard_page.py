"""Test data for the dashboard: made-up numbers of two sites."""

from utilities.types.json import Json

ALL_SITES = "All sites"
ONE_SITE = "SauceDemo"
SUMMARY: list[Json] = [
    {"site": "saucedemo", "page": "cart", "cases": 3, "automated": 1, "open_bugs": 0},
    {"site": "saucedemo", "page": "login", "cases": 1, "automated": 1, "open_bugs": 2},
    {"site": "toolshop", "page": "home", "cases": 6, "automated": 6, "open_bugs": 1},
]
# Test cases, automated share and open bugs.
FIGURES_OF_ALL = ["10", "80%", "3"]
FIGURES_OF_ONE = ["4", "50%", "2"]
SITES = ["Toolshop", "SauceDemo", "Test Runner"]
PAGES_OF_ONE = ["Cart", "Login"]
