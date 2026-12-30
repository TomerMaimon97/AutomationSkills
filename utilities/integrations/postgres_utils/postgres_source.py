"""Postgres integration: opens connections to one database."""

from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


class PostgresSource:
    """Remembers the address of a database, which holds a password, and never shows it."""

    def __init__(self, url: str) -> None:
        self._url = url

    def connect(self) -> PostgresDatabase:
        """Open a new connection."""
        return PostgresDatabase(self._url)
