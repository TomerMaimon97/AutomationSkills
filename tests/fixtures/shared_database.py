"""A database source that gives every request the connection of the test."""

from collections.abc import Iterator
from contextlib import contextmanager

from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


class SharedDatabase:
    """Lets a server work inside the test, so that its changes disappear with the test."""

    def __init__(self, tables: PostgresDatabase) -> None:
        self._tables = tables

    @contextmanager
    def connect(self) -> Iterator[PostgresDatabase]:
        """Undo what a failed request changed, as its own connection would."""
        self._tables.execute("SAVEPOINT request")
        try:
            yield self._tables
        except Exception:
            self._tables.execute("ROLLBACK TO SAVEPOINT request")
            raise
