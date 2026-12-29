"""Test data for the payment check. No card or account exists."""

from dataclasses import replace
from datetime import UTC, datetime
from http import HTTPStatus
from pathlib import Path
from typing import ClassVar

from resources.types.toolshop.payment_page import (
    BankTransfer,
    BuyNowPayLater,
    CashOnDelivery,
    CreditCard,
    GiftCard,
    Payment,
    PaymentCase,
    PaymentMethod,
    PaymentRow,
)
from utilities.integrations.pandas_utils.pandas_table import PandasTable

_THIS_YEAR = datetime.now(UTC).year
_THIS_MONTH = datetime.now(UTC).month
_LAST_MONTH = f"{_THIS_MONTH - 1:02}/{_THIS_YEAR}" if _THIS_MONTH > 1 else f"12/{_THIS_YEAR - 1}"

BANK_TRANSFER = BankTransfer(
    bank_name="Fake Bank", account_name="Jo O'Test-Jr. 2", account_number="1234567890"
)
CREDIT_CARD = CreditCard(
    credit_card_number="1111-2222-3333-4444",
    expiration_date=f"{_THIS_MONTH:02}/{_THIS_YEAR + 2}",
    cvv="739",
    card_holder_name="Jo Test",
)
GIFT_CARD = GiftCard(gift_card_number="TEST0000TEST0000", validation_code="AB12")
CASH_ON_DELIVERY = CashOnDelivery()
INSTALMENTS = BuyNowPayLater(monthly_installments="3")
# Its CVV is unlike any other number that an invoice page shows. TC-0128
OTHER_CVV_CARD = replace(CREDIT_CARD, cvv="987")


class PaymentCaseFactory:
    """Makes payments from the rows of a table, each with at most one change to a valid one."""

    _valid: ClassVar[dict[PaymentMethod, Payment]] = {
        payment.method: payment
        for payment in (BANK_TRANSFER, CREDIT_CARD, GIFT_CARD, INSTALMENTS, CASH_ON_DELIVERY)
    }
    # What a row may write in braces, because a fixed date would expire.
    _dates: ClassVar[dict[str, object]] = {
        "last_month": _LAST_MONTH,
        "valid_year": _THIS_YEAR + 2,
    }

    def build(self, row: PaymentRow) -> PaymentCase:
        """Return the payment of a row. A refusal must name the field that was changed."""
        payment = self._valid[row.method]
        if row.field is not None:
            value = None if row.value is None else row.value.format(**self._dates)
            payment = replace(payment, **{row.field: value})
        is_refused = row.status == HTTPStatus.UNPROCESSABLE_ENTITY
        wrong_fields = {f"payment_details.{row.field}"} if is_refused else set[str]()
        return PaymentCase(
            name=row.name,
            payment=payment,
            status=row.status,
            wrong_fields=frozenset(wrong_fields),
        )


# TC-0121
PAYMENT_CASES = tuple(
    PaymentCaseFactory().build(row)
    for row in PandasTable(Path(__file__).with_name("payment_page_cases.csv"), PaymentRow).rows()
)
