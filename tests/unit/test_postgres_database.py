"""Tests for the Postgres integration. Those with a table need a running database."""

import pytest

from resources.test_data.database import (
    ADD_PRODUCT,
    CREATE_TABLE,
    FIND_BY_NAME,
    HOSTILE_PRODUCT,
    UNREADABLE_ADDRESS,
    UNREADABLE_PASSWORD,
)
from resources.test_data.products import PLIERS
from resources.types.product import Product
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.verifications import ItemsVerifier, ValueVerifier


def test_saved_rows_come_back_as_dataclasses(database: PostgresDatabase) -> None:
    database.execute(CREATE_TABLE)
    for product in (PLIERS, HOSTILE_PRODUCT):
        database.execute(ADD_PRODUCT, [product.name, product.price])

    # A value that was read as part of the query would drop the table.
    found = database.rows(Product, FIND_BY_NAME, [HOSTILE_PRODUCT.name])
    ValueVerifier(found).equals([HOSTILE_PRODUCT])
    ValueVerifier(database.rows(Product, FIND_BY_NAME, [PLIERS.name])).equals([PLIERS])


def test_a_failed_connection_does_not_show_the_address() -> None:
    with pytest.raises(ConnectionError) as caught:
        PostgresDatabase(UNREADABLE_ADDRESS)

    ItemsVerifier(str(caught.value)).excludes(UNREADABLE_PASSWORD)
    # Otherwise the original error, with the address, is printed as well.
    ValueVerifier(caught.value.__context__).equals(None)
