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
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0162")
@pytest.mark.parametrize("session", [None, VALID_SESSION], ids=["no token", "made-up token"])
def test_account_data_needs_a_valid_token(
    toolshop: ToolshopManager, session: MockedSession | None
) -> None:
    """Profile, favourites, invoices and messages are all closed without a valid token."""
    token = session.token if session else None

    Verify.response(toolshop.api.users.me(token)).has_status(401)
    Verify.response(toolshop.api.favorites.list_own(token)).has_status(401)
    Verify.response(toolshop.api.invoices.list_own(token)).has_status(401)
    Verify.response(toolshop.api.messages.list_own(token)).has_status(401)


@pytest.mark.security
@pytest.mark.testcase("TC-0165")
def test_customer_reads_only_their_own_profile(
    toolshop: ToolshopManager, customer: SignedInCustomer, other_customer: SignedInCustomer
) -> None:
    """A customer can read their own profile, and nobody else can.

    Flow: read it as the owner, then as another customer, whose refusal must reveal nothing.
    """
    own = Verify.response(toolshop.api.users.read(customer.id, customer.token)).has_status(200)
    Verify.value(own.fits(Profile).email, Check.EMAIL).equals(customer.account.email)

    refused = toolshop.api.users.read(customer.id, other_customer.token)

    Verify.response(refused).has_status(404)
    Verify.items(refused.text()).excludes(customer.account.email).excludes(
        customer.account.last_name
    )


@pytest.mark.security
@pytest.mark.testcase("TC-0166")
@pytest.mark.parametrize("is_whole", [True, False], ids=["PUT", "PATCH"])
def test_customer_changes_only_their_own_profile(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    is_whole: bool,
) -> None:
    """Only the owner can change a profile, with either way of sending the change.

    Flow: try as another customer, check that nothing changed, then do the same as the owner.
    """
    changed = replace(customer.account, phone=NEW_PHONE)
    before = toolshop.api.users.me(customer.token)
    Verify.response(before).has_status(200)

    refused = toolshop.api.users.change_phone(
        customer.id, changed, other_customer.token, is_whole=is_whole
    )
    Verify.response(refused).has_status(403)

    after = toolshop.api.users.me(customer.token)
    Verify.response(after).has_status(200)
    # Compared here, so that the report does not show the whole profile.
    is_unchanged = after.json() == before.json()
    Verify.value(is_unchanged, Check.PROFILE_UNCHANGED).equals(expected=True)

    # The owner's request works, so the refused one was valid.
    accepted = toolshop.api.users.change_phone(
        customer.id, changed, customer.token, is_whole=is_whole
    )
    Verify.response(accepted).has_status(200)
    profile = Verify.response(toolshop.api.users.me(customer.token)).has_status(200).fits(Profile)
    Verify.value(profile.phone, Check.PHONE).equals(NEW_PHONE)


@pytest.mark.security
@pytest.mark.testcase("TC-0168")
@pytest.mark.parametrize("case", REFUSED_CHANGES, ids=[case.name for case in REFUSED_CHANGES])
def test_new_password_that_breaks_a_rule_is_refused(
    toolshop: ToolshopManager, customer: SignedInCustomer, case: RefusedChange
) -> None:
    """A new password that breaks a rule is refused with the reason, and the old one still works."""
    change = case.change_from(customer.account.password)

    refused = toolshop.api.users.change_password(change, customer.token)

    refusal = Verify.response(refused).has_status(case.status).fits(FieldErrors)
    Verify.value(set(refusal.errors), Check.WRONG_FIELDS).equals(case.wrong_fields)
    Verify.items(refused.text()).includes(case.reason)

    Verify.response(toolshop.api.users.log_in(customer.account)).has_status(200).fits(AccessToken)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0172")
def test_customer_reads_only_their_own_favourites(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    favorite: Favorite,
) -> None:
    """A customer finds and opens their own favourites, and never those of others.

    Flow: list and open the favourite as its owner, then do the same as another customer.
    """
    own = Verify.response(toolshop.api.favorites.list_own(customer.token)).has_status(200)
    Verify.value(own.fits_each(Favorite), Check.FAVORITES).equals([favorite])
    opened = toolshop.api.favorites.read(favorite.id, customer.token)
    read = Verify.response(opened).has_status(200).fits(Favorite)
    Verify.value(read, Check.FAVORITE).equals(favorite)

    others = Verify.response(toolshop.api.favorites.list_own(other_customer.token)).has_status(200)
    Verify.value(others.fits_each(Favorite), Check.FAVORITES).equals([])

    answer = toolshop.api.favorites.read(favorite.id, other_customer.token)
    # A crash, an ended session or a malformed request would prove nothing about access.
    Verify.response(answer).has_no_server_error()
    Verify.items((401, 422)).excludes(answer.status)
    # Known bug: another customer can read the favourite, with the ID of its owner.
    with KnownDefect(Defect.ACCOUNT_FAVORITE_READ):
        Verify.items(answer.text()).excludes(favorite.user_id).excludes(favorite.product_id)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0173")
def test_customer_cannot_remove_another_customers_favourite(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    favorite: Favorite,
) -> None:
    """A customer cannot remove a favourite of someone else, and is told so.

    Flow: remove it as another customer, check that the owner still has it, then check the answer.
    """
    removed = toolshop.api.favorites.remove(favorite.id, other_customer.token)

    left = Verify.response(toolshop.api.favorites.list_own(customer.token)).has_status(200)
    Verify.value(left.fits_each(Favorite), Check.FAVORITES).equals([favorite])

    # Any other answer would be a new problem, not the known one.
    Verify.items((204, 404)).includes(removed.status)
    # Known bug: the API answers as if it had removed the favourite.
    with KnownDefect(Defect.ACCOUNT_FAVORITE_REMOVAL):
        Verify.response(removed).has_status(404)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0174")
def test_customer_finds_only_their_own_invoices(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    invoice: Invoice,
) -> None:
    """An invoice can be listed, found and opened only by the customer it belongs to.

    Flow: list and search as both customers, then open the invoice as both.
    """
    listed = Verify.response(toolshop.api.invoices.list_own(customer.token)).has_status(200)
    Verify.value(listed.fits(InvoiceList).ids, Check.INVOICES).equals([invoice.id])
    found = toolshop.api.invoices.search(invoice.invoice_number, customer.token)
    own = Verify.response(found).has_status(200).fits(InvoiceList)
    Verify.value(own.ids, Check.INVOICES).equals([invoice.id])

    listed = Verify.response(toolshop.api.invoices.list_own(other_customer.token)).has_status(200)
    Verify.value(listed.fits(InvoiceList).ids, Check.INVOICES).equals([])
    found = toolshop.api.invoices.search(invoice.invoice_number, other_customer.token)
    others = Verify.response(found).has_status(200).fits(InvoiceList)
    Verify.value(others.ids, Check.INVOICES).equals([])

    opened = Verify.response(toolshop.api.invoices.read(invoice.id, customer.token)).has_status(200)
    Verify.value(opened.fits(InvoiceDetails).invoice_number, Check.INVOICE_NUMBER).equals(
        invoice.invoice_number
    )

    refused = toolshop.api.invoices.read(invoice.id, other_customer.token)
    Verify.response(refused).has_status(404)
    Verify.items(refused.text()).excludes(invoice.invoice_number)


@pytest.mark.security
@pytest.mark.testcase("TC-0175")
def test_customer_reads_only_their_own_messages(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
) -> None:
    """A message can be listed and read only by the customer who sent it.

    Flow: list and open the message as its sender, then do the same as another customer.
    """
    own = Verify.response(toolshop.api.messages.list_own(customer.token)).has_status(200)
    Verify.value(own.fits(MessageList).data, Check.MESSAGES).equals([message])
    opened = Verify.response(toolshop.api.messages.read(message.id, customer.token)).has_status(200)
    Verify.value(opened.fits(MessageThread).message, Check.MESSAGE_TEXT).equals(message.message)

    others = Verify.response(toolshop.api.messages.list_own(other_customer.token)).has_status(200)
    Verify.value(others.fits(MessageList).data, Check.MESSAGES).equals([])

    answer = toolshop.api.messages.read(message.id, other_customer.token)
    # The API answers 200 with an empty list. Only that it reveals nothing is settled, but a
    # crash, an ended session or a malformed request would not prove it.
    Verify.response(answer).has_no_server_error()
    Verify.items((401, 422)).excludes(answer.status)
    # By the field's name, because an ID on staging is a short number that dates also contain.
    Verify.items(answer.text()).excludes(message.message).excludes(OWNER_FIELD)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0176")
def test_customer_cannot_reply_to_another_customers_message(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
) -> None:
    """A customer cannot reply to a message of someone else.

    Flow: reply as the sender, then as another customer, and check that only the first is stored.
    """
    own, foreign = ContactMessageFactory().build().text, ContactMessageFactory().build().text
    Verify.response(toolshop.api.messages.reply(message.id, own, customer.token)).has_status(201)
    before = Verify.response(toolshop.api.messages.read(message.id, customer.token)).has_status(200)
    Verify.value(before.fits(MessageThread).reply_texts, Check.REPLIES).equals([own])

    answer = toolshop.api.messages.reply(message.id, foreign, other_customer.token)
    # A crash, an ended session or a malformed request would prove nothing about access.
    Verify.response(answer).has_no_server_error()
    Verify.items((401, 422)).excludes(answer.status)

    after = Verify.response(toolshop.api.messages.read(message.id, customer.token)).has_status(200)
    # Both replies or only the first: anything else would be a new problem.
    replies = after.fits(MessageThread).reply_texts
    Verify.items(([own], sorted([own, foreign]))).includes(replies)
    # Known bug: the reply of the other customer is stored too.
    with KnownDefect(Defect.ACCOUNT_REPLY):
        Verify.value(replies, Check.REPLIES).equals([own])


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0177")
def test_customer_cannot_change_another_customers_message_status(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
) -> None:
    """A customer cannot change the status of a message of someone else.

    Flow: try to set it to resolved as another customer, then read the status as the sender.
    """
    Verify.value(message.status, Check.MESSAGE_STATUS).equals(MessageStatus.NEW)

    answer = toolshop.api.messages.change_status(
        message.id, MessageStatus.RESOLVED, other_customer.token
    )
    # A crash, an ended session or a malformed request would prove nothing about access.
    Verify.response(answer).has_no_server_error()
    Verify.items((401, 422)).excludes(answer.status)

    after = Verify.response(toolshop.api.messages.read(message.id, customer.token)).has_status(200)
    status = after.fits(MessageThread).status
    Verify.items((message.status, MessageStatus.RESOLVED)).includes(status)
    # Known bug: the status changes.
    with KnownDefect(Defect.ACCOUNT_MESSAGE_STATUS):
        Verify.value(status, Check.MESSAGE_STATUS).equals(MessageStatus.NEW)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0191")
@pytest.mark.parametrize("is_whole", [True, False], ids=["PUT", "PATCH"])
def test_customer_cannot_change_another_customers_invoice(  # noqa: PLR0913, PLR0917 - fixtures
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    order: Order,
    invoice: Invoice,
    is_whole: bool,
) -> None:
    """Only the owner can change the address of an invoice, with either way of sending the change.

    Flow: try as another customer, check that nothing changed, then do the same as the owner.
    """
    changed = replace(order, address=replace(order.address, street=NEW_STREET))
    before = toolshop.api.invoices.read(invoice.id, customer.token)
    Verify.response(before).has_status(200)

    refused = toolshop.api.invoices.change_street(
        invoice.id, changed, other_customer.token, is_whole=is_whole
    )
    Verify.response(refused).has_status(404)

    after = toolshop.api.invoices.read(invoice.id, customer.token)
    Verify.response(after).has_status(200)
    # Compared here, so that the report does not show the whole invoice.
    is_unchanged = after.json() == before.json()
    Verify.value(is_unchanged, Check.INVOICE_UNCHANGED).equals(expected=True)

    # The owner's request works, so the refused one was valid.
    accepted = toolshop.api.invoices.change_street(
        invoice.id, changed, customer.token, is_whole=is_whole
    )
    Verify.response(accepted).has_status(200)
    saved = toolshop.api.invoices.read(invoice.id, customer.token)
    details = Verify.response(saved).has_status(200).fits(InvoiceDetails)
    Verify.value(details.billing_street, Check.STREET).equals(NEW_STREET)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0192")
def test_customer_cannot_change_another_customers_order_status(
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    invoice: Invoice,
) -> None:
    """A customer cannot change the status of an order of someone else.

    Flow: read the first status, try to put the order on hold as another customer, read it again.
    """
    before = Verify.response(toolshop.api.invoices.read(invoice.id, customer.token)).has_status(200)
    first = before.fits(InvoiceDetails).status
    Verify.value(first, Check.ORDER_STATUS).equals(OrderStatus.AWAITING_FULFILLMENT)

    answer = toolshop.api.invoices.change_status(
        invoice.id, OrderStatus.ON_HOLD, STATUS_REASON, other_customer.token
    )
    # A crash, an ended session or a malformed request would prove nothing about access.
    Verify.response(answer).has_no_server_error()
    Verify.items((401, 422)).excludes(answer.status)

    after = Verify.response(toolshop.api.invoices.read(invoice.id, customer.token)).has_status(200)
    status = after.fits(InvoiceDetails).status
    Verify.items((first, OrderStatus.ON_HOLD)).includes(status)
    # Known bug: the status changes.
    with KnownDefect(Defect.ACCOUNT_ORDER_STATUS):
        Verify.value(status, Check.ORDER_STATUS).equals(first)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0193")
@pytest.mark.parametrize("field", PROTECTED_FIELDS, ids=[field.name for field in PROTECTED_FIELDS])
def test_protected_account_fields_do_not_change_the_sign_in(
    toolshop: ToolshopManager, customer: SignedInCustomer, field: ProtectedField
) -> None:
    """A customer cannot change how they sign in by sending protected fields.

    Flow: send one protected field with a profile change, then sign in as before.
    """
    changed = toolshop.api.users.change(customer.id, {field.name: field.value}, customer.token)
    # Whether the shop refuses or ignores the field is not settled, but it must have decided.
    Verify.items(DECIDED_STATUSES).includes(changed.status)

    # Signing in must work as before. The only other outcome allowed here is the known one.
    answer = toolshop.api.users.log_in(customer.account)
    outcome = (answer.status, Verify.response(answer).fits(SignInOutcome).requires_totp)
    Verify.items((SIGNED_IN, field.effect)).includes(outcome)
    # Known bug: the field is stored, and changes the sign-in.
    with KnownDefect(Defect.ACCOUNT_PROTECTED_FIELDS):
        Verify.value(outcome, Check.SIGN_IN_ANSWER).equals(SIGNED_IN)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0194")
def test_customer_cannot_become_an_administrator(
    toolshop: ToolshopManager, customer: SignedInCustomer
) -> None:
    """A customer cannot make themselves an administrator.

    Flow: send the administrator role with a profile change, sign in again, ask for all customers.
    """
    changed = toolshop.api.users.change(customer.id, ADMIN_ROLE, customer.token)
    Verify.items(DECIDED_STATUSES).includes(changed.status)

    signed_in = Verify.response(toolshop.api.users.log_in(customer.account)).has_status(200)
    # The role is written in the token, so only a new one could carry it.
    refused = toolshop.api.users.list_all(signed_in.fits(AccessToken).access_token)
    Verify.response(refused).has_status(403)
