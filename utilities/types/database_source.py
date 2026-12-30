"""Something that opens connections to a database."""

from contextlib import AbstractContextManager
from typing import Protocol

from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


class DatabaseSource(Protocol):
    """Gives each request a connection of its own."""

    def connect(self) -> AbstractContextManager[PostgresDatabase]:
        """Return a connection that saves its changes when its ``with`` block succeeds.

        Raises:
            ConnectionError: If the database does not answer.
        """
        ...
