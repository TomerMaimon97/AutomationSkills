"""Shared test setup. Fixtures live in ``tests/fixtures`` as plugins."""

pytest_plugins = [
    "tests.fixtures.database",
    "tests.fixtures.model_server",
    "tests.fixtures.environment",
    "utilities.integrations.playwright_utils.playwright_fixtures",
    "tests.fixtures.toolshop",
    "tests.fixtures.saucedemo",
    "tests.fixtures.test_runner",
    "tests.fixtures.test_runner_site",
]
