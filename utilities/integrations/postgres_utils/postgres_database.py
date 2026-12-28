"""Postgres integration: the database that keeps this project's own data."""

from collections.abc import Mapping, Sequence
from types import TracebackType
from typing import Final, LiteralString, Self

import psycopg
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import class_row

from resources.messages import Failure
from resources.names import LOCAL_HOSTS

type Parameters = Sequence[object] | Mapping[str, object]

_LIMIT_TIME: Final = "SELECT set_config('statement_timeout', %s, true)"


class PostgresDatabase:
    """One connection. Changes are saved when the ``with`` block ends without an error.

    A connection to another computer is always encrypted, and does not prepare
    queries, which a shared connection pool cannot do.

    Queries must be fixed text, and values go in ``parameters``, so that no value
    can change what a query does.

    Example:
        with PostgresDatabase(url) as database:
            runs = database.rows(Run, "SELECT id, name FROM runs WHERE id = %s", [run_id])
    """

    connect_seconds = 10
    query_seconds = 10

    def __init__(self, url: str) -> None:
        try:
            if self.is_local(url):
                self._connection = psycopg.connect(url, connect_timeout=self.connect_seconds)
            else:
                self._connection = psycopg.connect(
                    url,
                    connect_timeout=self.connect_seconds,
                    prepare_threshold=None,
                    sslmode="require",
                )
            # For this transaction only, because a pool shares its connections.
            self.execute(_LIMIT_TIME, [f"{self.query_seconds}s"])
        except psycopg.Error as error:
            problem = type(error).__name__
        else:
            return
        # Psycopg's own text can quote the address, which holds the password.
        raise ConnectionError(Failure.NO_DATABASE.format(problem=problem))

    @staticmethod
    def is_local(url: str) -> bool:
        """Return whether an address is on this computer."""
        try:
            settings = conninfo_to_dict(url)
        except psycopg.Error:
            return False
        # An address can name several hosts, or hide the real one in "hostaddr".
        hosts = f"{settings.get('host', '')},{settings.get('hostaddr') or 'localhost'}"
        return LOCAL_HOSTS.issuperset(hosts.split(","))

    def undo(self) -> None:
        """Forget every change made since the connection was opened."""
        self._connection.rollback()

    def execute(self, query: LiteralString, parameters: Parameters = ()) -> None:
        """Run a statement that returns nothing."""
        self._connection.execute(query, parameters)

    def rows[Model](
        self, model: type[Model], query: LiteralString, parameters: Parameters = ()
    ) -> list[Model]:
        """Return every row as a dataclass whose fields are named like the columns."""
        with self._connection.cursor(row_factory=class_row(model)) as cursor:
            return cursor.execute(query, parameters).fetchall()

    def __enter__(self) -> Self:
        self._connection.__enter__()
        return self

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._connection.__exit__(exception_type, exception, traceback)
