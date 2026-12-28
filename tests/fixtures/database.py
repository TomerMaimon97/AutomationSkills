"""Fixtures for this project's own database."""

import os
from collections.abc import Iterator

import pytest

from resources.messages import PolicyMessage
from resources.names import EnvironmentVariable
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


@pytest.fixture
def database_url() -> str:
    """Return the address of a local database, or skip the test."""
    url = os.environ.get(EnvironmentVariable.DATABASE_URL)
    if not url:
        pytest.skip(PolicyMessage.NO_DATABASE.format(name=EnvironmentVariable.DATABASE_URL))
    if not PostgresDatabase.is_local(url):
        pytest.skip(PolicyMessage.DATABASE_IS_LOCAL)
    return url


@pytest.fixture
def database(database_url: str) -> Iterator[PostgresDatabase]:
    """Connect to a local database, and undo every change after the test."""
    with PostgresDatabase(database_url) as database:
        yield database
        database.undo()
