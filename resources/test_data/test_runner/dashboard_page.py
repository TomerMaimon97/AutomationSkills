"""Test data for the dashboard: made-up numbers of two sites."""

from resources.types.test_runner.dashboard_page import DashboardFigures
from utilities.types.json import Json

ALL_SITES = "All sites"
ONE_SITE = "SauceDemo"
SUMMARY: list[Json] = [
    {"site": "saucedemo", "page": "cart", "cases": 3, "automated": 1, "open_bugs": 0},
    {"site": "saucedemo", "page": "login", "cases": 1, "automated": 1, "open_bugs": 2},
    {"site": "toolshop", "page": "home", "cases": 6, "automated": 6, "open_bugs": 1},
]
FIGURES_OF_ALL = DashboardFigures(cases="10", automated="80%", open_bugs="3")
FIGURES_OF_ONE = DashboardFigures(cases="4", automated="50%", open_bugs="2")
SITES = ["Toolshop", "SauceDemo", "Test Runner"]
PAGES_OF_ONE = ["Cart", "Login"]
