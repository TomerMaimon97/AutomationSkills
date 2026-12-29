"""Payment details that tests send. All of them are made up."""

from dataclasses import asdict, dataclass, field, fields
from enum import StrEnum
from typing import ClassVar

from utilities.types.json import Json


class PaymentMethod(StrEnum):
    """Ways to pay, as the API names them."""

    BANK_TRANSFER = "bank-transfer"
    CASH_ON_DELIVERY = "cash-on-delivery"
    CREDIT_CARD = "credit-card"
    BUY_NOW_PAY_LATER = "buy-now-pay-later"
    GIFT_CARD = "gift-card"


@dataclass(frozen=True, slots=True, kw_only=True)
class Payment:
    """A way to pay. Each subclass adds the details that its method needs."""

    method: ClassVar[PaymentMethod]

    @property
    def details(self) -> dict[str, str]:
        """The details by name, which the page and the API share. ``None`` is left out."""
        return {name: value for name, value in asdict(self).items() if value is not None}

    @property
    def secret_details(self) -> set[str]:
        """The names of the details that never appear in output."""
        return {detail.name for detail in fields(self) if not detail.repr}

    def as_json(self) -> dict[str, Json]:
        """Return the payment as the API expects it."""
        return {"payment_method": self.method, "payment_details": {**self.details}}


@dataclass(frozen=True, slots=True, kw_only=True)
class CashOnDelivery(Payment):
    """Payment at the door, without details."""

    method = PaymentMethod.CASH_ON_DELIVERY


@dataclass(frozen=True, slots=True, kw_only=True)
class BankTransfer(Payment):
    """Payment from a bank account."""

    method = PaymentMethod.BANK_TRANSFER
    bank_name: str
    account_name: str
    account_number: str | None = field(repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class CreditCard(Payment):
    """Payment by card. Its number and CVV never appear in output."""

    method = PaymentMethod.CREDIT_CARD
    credit_card_number: str = field(repr=False)
    expiration_date: str
    cvv: str = field(repr=False)
    card_holder_name: str


@dataclass(frozen=True, slots=True, kw_only=True)
class GiftCard(Payment):
    """Payment by gift card. Its number and code never appear in output."""

    method = PaymentMethod.GIFT_CARD
    gift_card_number: str = field(repr=False)
    validation_code: str = field(repr=False)


@dataclass(frozen=True, slots=True, kw_only=True)
class BuyNowPayLater(Payment):
    """Payment in monthly instalments."""

    method = PaymentMethod.BUY_NOW_PAY_LATER
    monthly_installments: str | None


@dataclass(frozen=True, slots=True, kw_only=True)
class PaymentRow:
    """A valid payment with one field changed, and the status that this gives."""

    name: str
    method: PaymentMethod
    # None changes nothing.
    field: str | None
    value: str | None
    status: int


@dataclass(frozen=True, slots=True, kw_only=True)
class PaymentCase:
    """One row of the decision table for the payment check."""

    name: str
    payment: Payment
    status: int = 200
    wrong_fields: frozenset[str] = frozenset()
