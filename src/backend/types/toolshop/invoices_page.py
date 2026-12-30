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


@dataclass(frozen=True, slots=True, kw_only=True)
class ListedInvoice:
    """An invoice as lists and searches show it."""

    id: str
    invoice_number: str


@dataclass(frozen=True, slots=True, kw_only=True)
class InvoiceList:
    """One page of a customer's invoices."""

    data: list[ListedInvoice]

    @property
    def ids(self) -> list[str]:
        """The IDs of the invoices, in the order of the API."""
        return [invoice.id for invoice in self.data]


@dataclass(frozen=True, slots=True, kw_only=True)
class InvoiceDetails:
    """An invoice as its own page shows it."""

    id: str
    invoice_number: str
    status: str
    billing_street: str
