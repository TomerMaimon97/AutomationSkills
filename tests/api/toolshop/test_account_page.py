"""API tests of the rules behind the Toolshop account pages.

The ``customer`` owns the data, and the ``other_customer`` tries to reach it.
"""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.account_page import (
    ADMIN_ROLE,
    DECIDED_STATUSES,
    NEW_PHONE,
    NEW_STREET,
    OWNER_FIELD,
    PROTECTED_FIELDS,
    REFUSED_CHANGES,
    SIGNED_IN,
)
from resources.test_data.toolshop.contact_page import ContactMessageFactory
from resources.test_data.toolshop.invoices_page import STATUS_REASON
from resources.test_data.toolshop.login_page import VALID_SESSION
from resources.types.toolshop.account_page import ProtectedField, RefusedChange
from resources.types.toolshop.contact_page import MessageStatus
from resources.types.toolshop.invoices_page import Order, OrderStatus
from resources.types.toolshop.login_page import MockedSession
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.refusal import FieldErrors
from src.backend.types.toolshop.favorites_page import Favorite
from src.backend.types.toolshop.invoices_page import Invoice, InvoiceDetails, InvoiceList
from src.backend.types.toolshop.messages_page import Message, MessageList, MessageThread
from src.backend.types.toolshop.users_page import (
    AccessToken,
    Profile,
    SignedInCustomer,
    SignInOutcome,
)
from utilities.known_defect import KnownDefect
from utilities.types.response import Response
from utilities.verifications.verify import Verify


def verify_understood(response: Response) -> None:
    """Verify that access rules decided about a request.

    A crash, an ended session or a malformed request would prove nothing about them.
    """
    Verify.response(response).has_no_server_error()
    Verify.items((401, 422)).excludes(response.status)


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("users", "favorites", "invoices", "messages")
@pytest.mark.testcase("TC-0162")
@pytest.mark.requirement("ACCOUNT-01")
@pytest.mark.parametrize("session", [None, VALID_SESSION], ids=["no token", "made-up token"])
def test_account_data_needs_a_valid_token(
    toolshop_api: ToolshopApi, session: MockedSession | None
) -> None:
    token = session.token if session else None

    Verify.response(toolshop_api.users.me(token)).has_status(401)
    Verify.response(toolshop_api.favorites.list_own(token)).has_status(401)
    Verify.response(toolshop_api.invoices.list_own(token)).has_status(401)
    Verify.response(toolshop_api.messages.list_own(token)).has_status(401)


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0165")
@pytest.mark.requirement("ACCOUNT-04")
def test_customer_reads_only_their_own_profile(
    toolshop_api: ToolshopApi, customer: SignedInCustomer, other_customer: SignedInCustomer
) -> None:
    own = Verify.response(toolshop_api.users.read(customer.id, customer.token)).has_status(200)
    Verify.value(own.fits(Profile).email, Check.EMAIL).equals(customer.account.email)

    refused = toolshop_api.users.read(customer.id, other_customer.token)

    Verify.response(refused).has_status(404)
    Verify.items(refused.text()).excludes(customer.account.email).excludes(
        customer.account.last_name
    )


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0166")
@pytest.mark.requirement("ACCOUNT-04")
@pytest.mark.parametrize("is_whole", [True, False], ids=["PUT", "PATCH"])
def test_customer_changes_only_their_own_profile(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    is_whole: bool,
) -> None:
    def change_phone(token: str) -> Response:
        if is_whole:
            changed = replace(customer.account, phone=NEW_PHONE)
            return toolshop_api.users.replace(customer.id, changed, token)
        return toolshop_api.users.change(customer.id, {"phone": NEW_PHONE}, token)

    before = toolshop_api.users.me(customer.token)
    Verify.response(before).has_status(200)

    Verify.response(change_phone(other_customer.token)).has_status(403)

    after = toolshop_api.users.me(customer.token)
    Verify.response(after).has_status(200)
    # Compared here, so that the report does not show the whole profile.
    is_unchanged = after.json() == before.json()
    Verify.value(is_unchanged, Check.PROFILE_UNCHANGED).equals(expected=True)
    Verify.response(change_phone(customer.token)).has_status(200)
    changed = Verify.response(toolshop_api.users.me(customer.token)).has_status(200).fits(Profile)
    Verify.value(changed.phone, Check.PHONE).equals(NEW_PHONE)


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0168")
@pytest.mark.requirement("ACCOUNT-06")
@pytest.mark.parametrize("case", REFUSED_CHANGES, ids=[case.name for case in REFUSED_CHANGES])
def test_new_password_that_breaks_a_rule_is_refused(
    toolshop_api: ToolshopApi, customer: SignedInCustomer, case: RefusedChange
) -> None:
    change = case.change_from(customer.account.password)

    refused = toolshop_api.users.change_password(change, customer.token)

    refusal = Verify.response(refused).has_status(case.status).fits(FieldErrors)
    Verify.value(set(refusal.errors), Check.WRONG_FIELDS).equals(case.wrong_fields)
    Verify.items(refused.text()).includes(case.reason)
    Verify.response(toolshop_api.users.log_in(customer.account)).has_status(200).fits(AccessToken)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("users", "favorites", "products")
@pytest.mark.testcase("TC-0172")
@pytest.mark.requirement("ACCOUNT-11")
def test_customer_reads_only_their_own_favourites(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    favorite: Favorite,
) -> None:
    own = Verify.response(toolshop_api.favorites.list_own(customer.token)).has_status(200)
    Verify.value(own.fits_each(Favorite), Check.FAVORITES).equals([favorite])
    opened = Verify.response(toolshop_api.favorites.read(favorite.id, customer.token)).has_status(
        200
    )
    Verify.value(opened.fits(Favorite), Check.FAVORITE).equals(favorite)
    others = Verify.response(toolshop_api.favorites.list_own(other_customer.token)).has_status(200)
    Verify.value(others.fits_each(Favorite), Check.FAVORITES).equals([])

    answer = toolshop_api.favorites.read(favorite.id, other_customer.token)

    verify_understood(answer)
    with KnownDefect(Defect.ACCOUNT_FAVORITE_READ):
        Verify.items(answer.text()).excludes(favorite.user_id).excludes(favorite.product_id)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("users", "favorites", "products")
@pytest.mark.testcase("TC-0173")
@pytest.mark.requirement("ACCOUNT-11")
def test_customer_cannot_remove_another_customers_favourite(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    favorite: Favorite,
) -> None:
    removed = toolshop_api.favorites.remove(favorite.id, other_customer.token)

    left = Verify.response(toolshop_api.favorites.list_own(customer.token)).has_status(200)
    Verify.value(left.fits_each(Favorite), Check.FAVORITES).equals([favorite])
    # Any other answer would be a new problem, not the known one.
    Verify.items((204, 404)).includes(removed.status)
    with KnownDefect(Defect.ACCOUNT_FAVORITE_REMOVAL):
        Verify.response(removed).has_status(404)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0174")
@pytest.mark.requirement("ACCOUNT-12")
def test_customer_finds_only_their_own_invoices(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    invoice: Invoice,
) -> None:
    for token, expected in ((customer.token, [invoice.id]), (other_customer.token, [])):
        for found in (
            toolshop_api.invoices.list_own(token),
            toolshop_api.invoices.search(invoice.invoice_number, token),
        ):
            invoices = Verify.response(found).has_status(200).fits(InvoiceList).data
            Verify.value([listed.id for listed in invoices], Check.INVOICES).equals(expected)

    own = Verify.response(toolshop_api.invoices.read(invoice.id, customer.token)).has_status(200)
    Verify.value(own.fits(InvoiceDetails).invoice_number, Check.INVOICE_NUMBER).equals(
        invoice.invoice_number
    )
    refused = toolshop_api.invoices.read(invoice.id, other_customer.token)
    Verify.response(refused).has_status(404)
    Verify.items(refused.text()).excludes(invoice.invoice_number)


@pytest.mark.security
@pytest.mark.requires_feature("users", "messages")
@pytest.mark.testcase("TC-0175")
@pytest.mark.requirement("ACCOUNT-13")
def test_customer_reads_only_their_own_messages(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
) -> None:
    own = Verify.response(toolshop_api.messages.list_own(customer.token)).has_status(200)
    Verify.value(own.fits(MessageList).data, Check.MESSAGES).equals([message])
    opened = Verify.response(toolshop_api.messages.read(message.id, customer.token)).has_status(200)
    Verify.value(opened.fits(MessageThread).message, Check.MESSAGE_TEXT).equals(message.message)
    others = Verify.response(toolshop_api.messages.list_own(other_customer.token)).has_status(200)
    Verify.value(others.fits(MessageList).data, Check.MESSAGES).equals([])

    answer = toolshop_api.messages.read(message.id, other_customer.token)

    # The API answers 200 with an empty list. Only that it reveals nothing is settled.
    verify_understood(answer)
    # By the field's name, because an ID on staging is a short number that dates also contain.
    Verify.items(answer.text()).excludes(message.message).excludes(OWNER_FIELD)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("users", "messages")
@pytest.mark.testcase("TC-0176")
@pytest.mark.requirement("ACCOUNT-14")
def test_customer_cannot_reply_to_another_customers_message(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
) -> None:
    own, foreign = ContactMessageFactory().build().text, ContactMessageFactory().build().text
    Verify.response(toolshop_api.messages.reply(message.id, own, customer.token)).has_status(201)
    before = Verify.response(toolshop_api.messages.read(message.id, customer.token)).has_status(200)
    Verify.value(before.fits(MessageThread).reply_texts, Check.REPLIES).equals([own])

    verify_understood(toolshop_api.messages.reply(message.id, foreign, other_customer.token))

    after = Verify.response(toolshop_api.messages.read(message.id, customer.token)).has_status(200)
    replies = after.fits(MessageThread).reply_texts
    Verify.items(([own], sorted([own, foreign]))).includes(replies)
    with KnownDefect(Defect.ACCOUNT_REPLY):
        Verify.value(replies, Check.REPLIES).equals([own])


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("users", "messages")
@pytest.mark.testcase("TC-0177")
@pytest.mark.requirement("ACCOUNT-15")
def test_customer_cannot_change_another_customers_message_status(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
) -> None:
    Verify.value(message.status, Check.MESSAGE_STATUS).equals(MessageStatus.NEW)

    verify_understood(
        toolshop_api.messages.change_status(
            message.id, MessageStatus.RESOLVED, other_customer.token
        )
    )

    after = Verify.response(toolshop_api.messages.read(message.id, customer.token)).has_status(200)
    status = after.fits(MessageThread).status
    Verify.items((message.status, MessageStatus.RESOLVED)).includes(status)
    with KnownDefect(Defect.ACCOUNT_MESSAGE_STATUS):
        Verify.value(status, Check.MESSAGE_STATUS).equals(MessageStatus.NEW)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0191")
@pytest.mark.requirement("ACCOUNT-16")
@pytest.mark.parametrize("is_whole", [True, False], ids=["PUT", "PATCH"])
def test_customer_cannot_change_another_customers_invoice(  # noqa: PLR0913, PLR0917 - fixtures
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    order: Order,
    invoice: Invoice,
    is_whole: bool,
) -> None:
    def change_street(token: str) -> Response:
        if is_whole:
            changed = replace(order, address=replace(order.address, street=NEW_STREET))
            return toolshop_api.invoices.replace(invoice.id, changed, token)
        return toolshop_api.invoices.change_street(invoice.id, NEW_STREET, token)

    before = toolshop_api.invoices.read(invoice.id, customer.token)
    Verify.response(before).has_status(200)

    Verify.response(change_street(other_customer.token)).has_status(404)

    after = toolshop_api.invoices.read(invoice.id, customer.token)
    Verify.response(after).has_status(200)
    # Compared here, so that the report does not show the whole invoice.
    is_unchanged = after.json() == before.json()
    Verify.value(is_unchanged, Check.INVOICE_UNCHANGED).equals(expected=True)
    # The owner's request works, so the refused one was valid.
    Verify.response(change_street(customer.token)).has_status(200)
    changed = toolshop_api.invoices.read(invoice.id, customer.token)
    details = Verify.response(changed).has_status(200).fits(InvoiceDetails)
    Verify.value(details.billing_street, Check.STREET).equals(NEW_STREET)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("carts", "products", "users", "invoices", "postcode_lookup")
@pytest.mark.testcase("TC-0192")
@pytest.mark.requirement("ACCOUNT-17")
def test_customer_cannot_change_another_customers_order_status(
    toolshop_api: ToolshopApi,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    invoice: Invoice,
) -> None:
    before = Verify.response(toolshop_api.invoices.read(invoice.id, customer.token)).has_status(200)
    first = before.fits(InvoiceDetails).status
    Verify.value(first, Check.ORDER_STATUS).equals(OrderStatus.AWAITING_FULFILLMENT)

    verify_understood(
        toolshop_api.invoices.change_status(
            invoice.id, OrderStatus.ON_HOLD, STATUS_REASON, other_customer.token
        )
    )

    after = Verify.response(toolshop_api.invoices.read(invoice.id, customer.token)).has_status(200)
    status = after.fits(InvoiceDetails).status
    Verify.items((first, OrderStatus.ON_HOLD)).includes(status)
    with KnownDefect(Defect.ACCOUNT_ORDER_STATUS):
        Verify.value(status, Check.ORDER_STATUS).equals(first)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0193")
@pytest.mark.requirement("ACCOUNT-18")
@pytest.mark.parametrize("field", PROTECTED_FIELDS, ids=[field.name for field in PROTECTED_FIELDS])
def test_protected_account_fields_do_not_change_the_sign_in(
    toolshop_api: ToolshopApi, customer: SignedInCustomer, field: ProtectedField
) -> None:
    changed = toolshop_api.users.change(customer.id, {field.name: field.value}, customer.token)
    # Whether the shop refuses or ignores the field is not settled, but it must have decided.
    Verify.items(DECIDED_STATUSES).includes(changed.status)

    answer = toolshop_api.users.log_in(customer.account)

    outcome = (answer.status, Verify.response(answer).fits(SignInOutcome).requires_totp)
    Verify.items((SIGNED_IN, field.effect)).includes(outcome)
    with KnownDefect(Defect.ACCOUNT_PROTECTED_FIELDS):
        Verify.value(outcome, Check.SIGN_IN_ANSWER).equals(SIGNED_IN)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0194")
@pytest.mark.requirement("ACCOUNT-18")
def test_customer_cannot_become_an_administrator(
    toolshop_api: ToolshopApi, customer: SignedInCustomer
) -> None:
    changed = toolshop_api.users.change(customer.id, ADMIN_ROLE, customer.token)
    Verify.items(DECIDED_STATUSES).includes(changed.status)

    signed_in = Verify.response(toolshop_api.users.log_in(customer.account)).has_status(200)

    # The role is written in the token, so only a new one could carry it.
    refused = toolshop_api.users.list_all(signed_in.fits(AccessToken).access_token)
    Verify.response(refused).has_status(403)
