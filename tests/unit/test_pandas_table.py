"""Tests for reading tables of test data from CSV files."""

from pathlib import Path

import pytest

from resources.names import ENCODING
from resources.test_data.tables import BAD_TABLES, GOOD_ROWS, GOOD_TABLE
from resources.types.table import TableRow
from utilities.integrations.pandas_utils.pandas_table import PandasTable, TableError
from utilities.verifications.verify import Verify


@pytest.fixture
def path(tmp_path: Path) -> Path:
    """Return the place of a table that does not exist yet."""
    return tmp_path / "table.csv"


def test_cells_become_the_types_of_the_row(path: Path) -> None:
    """Every cell of a table becomes the type that its row asks for."""
    path.write_text(GOOD_TABLE, encoding=ENCODING)

    Verify.value(PandasTable(path, TableRow).rows()).equals(GOOD_ROWS)


@pytest.mark.parametrize(("content", "problem"), BAD_TABLES.values(), ids=list(BAD_TABLES))
def test_a_mistake_in_a_table_is_reported_with_its_file(
    path: Path, content: str, problem: str
) -> None:
    """A mistake in a table is reported with the name of the file and the problem."""
    path.write_text(content, encoding=ENCODING)

    with pytest.raises(TableError) as caught:
        PandasTable(path, TableRow).rows()

    Verify.items(str(caught.value)).includes(f"{path.name}: {problem}")


def test_a_missing_table_is_reported(path: Path) -> None:
    """A table that does not exist is reported by name."""
    with pytest.raises(TableError, match=path.name):
        PandasTable(path, TableRow).rows()
