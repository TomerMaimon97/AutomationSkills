"""Customer details for a SauceDemo order."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class Customer:
    """Who receives an order."""

    first_name: str
    last_name: str
    postal_code: str
