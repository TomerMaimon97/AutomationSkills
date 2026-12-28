"""Queries and rows for testing the database connection."""

from typing import Final

from resources.types.product import Product

# A temporary table disappears with the connection, so nothing is left behind.
CREATE_TABLE: Final = "CREATE TEMPORARY TABLE products (name text, price float8)"
ADD_PRODUCT: Final = "INSERT INTO products (name, price) VALUES (%s, %s)"
FIND_BY_NAME: Final = "SELECT name, price FROM products WHERE name = %s"
HOSTILE_PRODUCT = Product(name="'); DROP TABLE products; --", price=1.5)
UNREADABLE_PASSWORD = "made-up-password"  # noqa: S105
# Psycopg quotes an address that it cannot read in its error.
UNREADABLE_ADDRESS = f"automation:{UNREADABLE_PASSWORD}@localhost"
