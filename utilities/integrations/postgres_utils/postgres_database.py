"""Postgres integration: the database that keeps this project's own data."""

from collections.abc import Sequence
from types import TracebackType
from typing import LiteralString, Self

import psycopg
from psycopg.rows import class_row

from resources.messages import Failure


class PostgresDatabase:
    """One connection. Changes are saved when the ``with`` block ends without an error.

    Queries must be fixed text, and values go in ``parameters``, so that no value
    can change what a query does.

    Example:
        with PostgresDatabase(url) as database:
            runs = database.rows(Run, "SELECT id, name FROM runs WHERE id = %s", [run_id])
    """

    connect_seconds = 10

    def __init__(self, url: str) -> None:
        try:
            self._connection = psycopg.connect(url, connect_timeout=self.connect_seconds)
        except psycopg.Error as error:
            problem = type(error).__name__
        else:
            return
        # Psycopg's own text can quote the address, which holds the password.
        raise ConnectionError(Failure.NO_DATABASE.format(problem=problem))

    def execute(self, query: LiteralString, parameters: Sequence[object] = ()) -> None:
        """Run a statement that returns nothing."""
        self._connection.execute(query, parameters)

    def rows[Model](
        self, model: type[Model], query: LiteralString, parameters: Sequence[object] = ()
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
