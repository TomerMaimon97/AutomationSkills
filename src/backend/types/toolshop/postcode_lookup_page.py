"""Data that the postcode lookup of the Toolshop API returns."""

from dataclasses import dataclass

from resources.types.toolshop.users_page import Address


@dataclass(frozen=True, slots=True, kw_only=True)
class FoundAddress:
    """The address that belongs to a postcode and house number."""

    street: str
    house_number: str
    city: str
    state: str
    country: str
    postcode: str

    def as_address(self) -> Address:
        """Return the address in the form that accounts and orders use."""
        return Address(
            street=self.street,
            city=self.city,
            state=self.state,
            country=self.country,
            postal_code=self.postcode,
        )
