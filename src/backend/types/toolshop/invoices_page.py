"""Data that the invoices page of the Toolshop API returns."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True, kw_only=True)
class Invoice:
    """The answer to an order. Its amounts are not rounded."""

    id: str
    invoice_number: str
    subtotal: Decimal
    additional_discount_amount: Decimal
    eco_discount_amount: Decimal
    total: Decimal
