"""Fixtures for this project's own database."""

import os
from collections.abc import Iterator

import pytest

from resources.messages import PolicyMessage
from resources.names import EnvironmentVariable
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


@pytest.fixture
def database() -> Iterator[PostgresDatabase]:
    """Connect to the database, or skip the test when none is set up."""
    url = os.environ.get(EnvironmentVariable.DATABASE_URL)
    if not url:
        pytest.skip(PolicyMessage.NO_DATABASE.format(name=EnvironmentVariable.DATABASE_URL))
    with PostgresDatabase(url) as database:
        yield database
