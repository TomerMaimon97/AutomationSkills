"""Pandas integration: tables of test data in CSV files."""

from dataclasses import MISSING, Field, fields
from pathlib import Path
from typing import Final

import pandas as pd
from pydantic import TypeAdapter, ValidationError

from resources.messages import Failure
from resources.names import ENCODING

EMPTY_TEXT: Final = "<empty>"


class TableError(Exception):
    """A table is missing, or does not fit the type of its rows."""


class PandasTable[Row]:
    """Reads a CSV file as dataclasses, one for each row.

    The columns are the fields of the dataclass, whose types decide what a cell means. A blank
    cell, or one left out at the end of a row, takes the default of its field, or ``None``.
    ``<empty>`` stands for an empty text.

    A mistake in the file is an error and never skips a row, because a lost row is a lost test.

    Example:
        QUANTITY_CASES = PandasTable(path, QuantityCase).rows()
    """

    def __init__(self, path: Path, row: type[Row]) -> None:
        self._path = path
        self._adapter = TypeAdapter(row)
        self._fields: dict[str, Field[object]] = {
            item.name: item
            for item in fields(row)  # type: ignore[arg-type] # Row is always a dataclass
        }

    def rows(self) -> tuple[Row, ...]:
        """Return every row.

        Raises:
            TableError: If the file is missing or empty, or a column or value is wrong.
        """
        records = self._read().to_dict(orient="records")
        return tuple(
            self._parse(number, {str(name): cell for name, cell in record.items()})
            for number, record in enumerate(records, start=1)
        )

    def _read(self) -> pd.DataFrame:
        try:
            # Everything is read as text: pandas would turn 0123 into 123, and NA into nothing.
            table = pd.read_csv(self._path, dtype=str, keep_default_na=False, encoding=ENCODING)
        except (OSError, ValueError) as error:
            raise self._error(str(error)) from error
        # With one cell too many, pandas takes the first column for the names of the rows.
        if not isinstance(table.index, pd.RangeIndex):
            raise self._error(Failure.TABLE_CELLS)
        if set(table.columns) != set(self._fields):
            raise self._error(
                Failure.TABLE_COLUMNS.format(
                    expected=sorted(self._fields), actual=sorted(table.columns)
                )
            )
        if table.empty:
            raise self._error(Failure.TABLE_EMPTY)
        return table

    def _parse(self, number: int, cells: dict[str, str]) -> Row:
        values = {
            name: self._value(cell)
            for name, cell in cells.items()
            if cell or not self._has_default(name)
        }
        try:
            return self._adapter.validate_python(values)
        except ValidationError as error:
            problems = "; ".join(
                Failure.FIELD.format(
                    field=".".join(str(part) for part in problem["loc"]), problem=problem["msg"]
                )
                for problem in error.errors(include_input=False)
            )
            raise self._error(Failure.TABLE_ROW.format(number=number, problems=problems)) from error

    def _has_default(self, name: str) -> bool:
        return self._fields[name].default is not MISSING

    @staticmethod
    def _value(cell: str) -> str | None:
        return "" if cell == EMPTY_TEXT else cell or None

    def _error(self, problem: str) -> TableError:
        return TableError(Failure.TABLE.format(file=self._path.name, problem=problem))
