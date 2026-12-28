"""Shared test setup. Fixtures live in ``tests/fixtures`` as plugins."""

pytest_plugins = ["tests.fixtures.environment", "tests.fixtures.network", "tests.fixtures.toolshop"]
