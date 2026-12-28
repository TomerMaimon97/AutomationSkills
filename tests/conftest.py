"""Shared test setup. Fixtures live in ``tests/fixtures`` as plugins."""

pytest_plugins = [
    "tests.fixtures.environment",
    "utilities.integrations.playwright_fixtures",
    "tests.fixtures.toolshop",
]
