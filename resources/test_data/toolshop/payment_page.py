"""Test data for the payment check. No card or account exists."""

from dataclasses import replace
from datetime import UTC, datetime

from resources.types.toolshop.payment_page import (
    BankTransfer,
    BuyNowPayLater,
    CashOnDelivery,
    CreditCard,
    GiftCard,
    Payment,
    PaymentCase,
)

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


def _refused(name: str, payment: Payment, field: str) -> PaymentCase:
    """Return a row whose payment breaks the rule of one field."""
    return PaymentCase(
        name=name,
        payment=payment,
        status=422,
        wrong_fields=frozenset({f"payment_details.{field}"}),
    )


# TC-0121. Each refused row changes one field of the valid one.
PAYMENT_CASES = (
    PaymentCase(name="bank transfer", payment=BANK_TRANSFER),
    _refused("digit in bank name", replace(BANK_TRANSFER, bank_name="Bank 1"), "bank_name"),
    _refused(
        "sign in account name", replace(BANK_TRANSFER, account_name="Jo@Test"), "account_name"
    ),
    _refused("letter in account", replace(BANK_TRANSFER, account_number="12a"), "account_number"),
    _refused("missing account", replace(BANK_TRANSFER, account_number=None), "account_number"),
    PaymentCase(name="card with CVV of 3", payment=CREDIT_CARD),
    PaymentCase(name="card with CVV of 4", payment=replace(CREDIT_CARD, cvv="1234")),
    _refused("CVV of 2", replace(CREDIT_CARD, cvv="12"), "cvv"),
    _refused("CVV of 5", replace(CREDIT_CARD, cvv="12345"), "cvv"),
    _refused(
        "card number without hyphens",
        replace(CREDIT_CARD, credit_card_number="1111222233334444"),
        "credit_card_number",
    ),
    _refused(
        "card number too short",
        replace(CREDIT_CARD, credit_card_number="1111-2222-3333-444"),
        "credit_card_number",
    ),
    _refused("expired", replace(CREDIT_CARD, expiration_date=_LAST_MONTH), "expiration_date"),
    _refused(
        "month 13",
        replace(CREDIT_CARD, expiration_date=f"13/{_THIS_YEAR + 2}"),
        "expiration_date",
    ),
    _refused("digit in holder", replace(CREDIT_CARD, card_holder_name="Jo 1"), "card_holder_name"),
    PaymentCase(name="gift card", payment=GIFT_CARD),
    _refused(
        "gift card number of 15",
        replace(GIFT_CARD, gift_card_number="TEST0000TEST000"),
        "gift_card_number",
    ),
    _refused(
        "gift card number of 17",
        replace(GIFT_CARD, gift_card_number="TEST0000TEST00001"),
        "gift_card_number",
    ),
    _refused(
        "hyphen in gift card number",
        replace(GIFT_CARD, gift_card_number="TEST-000TEST0000"),
        "gift_card_number",
    ),
    _refused("code of 3", replace(GIFT_CARD, validation_code="AB1"), "validation_code"),
    _refused("code of 5", replace(GIFT_CARD, validation_code="AB123"), "validation_code"),
    *(
        PaymentCase(name=f"{count} instalments", payment=BuyNowPayLater(monthly_installments=count))
        for count in ("3", "6", "9", "12")
    ),
    _refused("no instalments", BuyNowPayLater(monthly_installments=None), "monthly_installments"),
    PaymentCase(name="cash on delivery", payment=CASH_ON_DELIVERY),
)
