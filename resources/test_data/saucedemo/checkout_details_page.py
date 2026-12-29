"""Test data for the customer details of a SauceDemo order."""

from pathlib import Path

from resources.types.saucedemo.checkout_details_page import Customer, MissingDetail
from utilities.integrations.pandas_utils.pandas_table import PandasTable

CUSTOMER = Customer(first_name="Ada", last_name="Tester", postal_code="12345")
# TC-0274
MISSING_DETAILS = PandasTable(
    Path(__file__).with_name("checkout_details_page_missing_details.csv"), MissingDetail
).rows()
