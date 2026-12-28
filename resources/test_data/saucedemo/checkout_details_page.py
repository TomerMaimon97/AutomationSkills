"""Test data for the customer details of a SauceDemo order."""

from dataclasses import replace

from resources.types.saucedemo.checkout_details_page import Customer

CUSTOMER = Customer(first_name="Ada", last_name="Tester", postal_code="12345")
NO_FIRST_NAME = replace(CUSTOMER, first_name="")
NO_LAST_NAME = replace(CUSTOMER, last_name="")
NO_POSTAL_CODE = replace(CUSTOMER, postal_code="")

FIRST_NAME_REQUIRED = "Error: First Name is required"
LAST_NAME_REQUIRED = "Error: Last Name is required"
POSTAL_CODE_REQUIRED = "Error: Postal Code is required"
