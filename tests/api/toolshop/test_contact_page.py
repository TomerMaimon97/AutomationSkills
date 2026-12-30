"""API tests of the rules behind the Toolshop contact page."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.contact_page import (
    BAD_EMAIL,
    BAD_EMAILS,
    EMPTY_TEXT_FILE,
    LONGEST_TEXT,
    REFUSED_FILES,
    ContactMessageFactory,
)
from resources.types.toolshop.contact_page import BadEmail, RefusedFile
from resources.types.toolshop.invoices_page import Guest
from src.backend.types.toolshop.messages_page import AttachmentRefusal, Message, MessageList
from src.backend.types.toolshop.users_page import SignedInCustomer
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.testcase("TC-0181")
@pytest.mark.parametrize("bad", BAD_EMAILS, ids=[case.name for case in BAD_EMAILS])
def test_guest_message_with_a_bad_email_is_refused(
    toolshop: ToolshopManager, guest: Guest, bad: BadEmail
) -> None:
    """A guest message with an empty or badly formed email address is refused with the reason."""
    refused = toolshop.api.messages.send_as_guest(
        ContactMessageFactory().build(), guest.full_name, bad.email
    )

    Verify.response(refused).has_status(422).refuses_only("email", BAD_EMAIL)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0182")
def test_guest_message_without_the_email_field_is_refused(
    toolshop: ToolshopManager, guest: Guest
) -> None:
    """A guest message without an email field is refused as a mistake, and does not crash the API.

    Flow: send the message with an email address, then the same message without one.
    """
    message = ContactMessageFactory().build()
    # The same message with an email works, so only the missing one can cause what follows.
    accepted = toolshop.api.messages.send_as_guest(message, guest.full_name, guest.email)
    Verify.response(accepted).has_status(200)

    refused = toolshop.api.messages.send_as_guest(message, guest.full_name, None)
    Verify.items((422, 500)).includes(refused.status)

    # Counts once the defect is gone: the refusal must then name the email.
    if refused.status == 422:
        Verify.response(refused).refuses_only("email", "email")
    # Known bug: the API answers with a server error.
    with KnownDefect(Defect.CONTACT_MISSING_EMAIL):
        Verify.response(refused).has_status(422)


@pytest.mark.testcase("TC-0183")
def test_message_length_limit_is_250(toolshop: ToolshopManager, customer: SignedInCustomer) -> None:
    """A message of 250 characters is stored, and one of 251 is refused.

    Flow: send both, then check that only the first is in the account.
    """
    longest = ContactMessageFactory().build(LONGEST_TEXT)
    too_long = ContactMessageFactory().build(LONGEST_TEXT + 1)

    Verify.response(toolshop.api.messages.send(longest, customer.token)).has_status(200)

    refused = toolshop.api.messages.send(too_long, customer.token)
    Verify.response(refused).has_status(422).refuses_only("message", str(LONGEST_TEXT))

    listed = Verify.response(toolshop.api.messages.list_own(customer.token)).has_status(200)
    texts = [message.message for message in listed.fits(MessageList).data]
    Verify.value(texts, Check.MESSAGES).equals([longest.text])


@pytest.mark.security
@pytest.mark.testcase("TC-0186")
@pytest.mark.parametrize("case", REFUSED_FILES, ids=[case.name for case in REFUSED_FILES])
def test_api_refuses_a_wrong_file(
    toolshop: ToolshopManager, customer: SignedInCustomer, message: Message, case: RefusedFile
) -> None:
    """The API itself refuses a wrong file with the reason, without help from the shop's form."""
    refused = toolshop.api.messages.attach(message.id, case.file, customer.token)

    refusal = Verify.response(refused).has_status(400).fits(AttachmentRefusal)
    Verify.items(" ".join(refusal.errors)).includes(case.reason)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0188")
@pytest.mark.parametrize(
    ("is_guest", "decided"),
    [(True, (200, 401, 403, 404)), (False, (200, 403, 404))],
    ids=["guest", "another customer"],
)
def test_only_the_sender_can_attach_a_file(  # noqa: PLR0913, PLR0917 - fixtures
    toolshop: ToolshopManager,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
    is_guest: bool,
    decided: tuple[int, ...],
) -> None:
    """Only the sender of a message can attach a file to it.

    Flow: attach a file as the sender, then try as a guest or as another customer.
    """
    own = toolshop.api.messages.attach(message.id, EMPTY_TEXT_FILE, customer.token)
    Verify.response(own).has_status(200)

    token = None if is_guest else other_customer.token
    attached = toolshop.api.messages.attach(message.id, EMPTY_TEXT_FILE, token)
    # Any other answer, such as an ended session, would say nothing about the access rule.
    Verify.items(decided).includes(attached.status)
    # Known bug: the file is accepted from anyone.
    with KnownDefect(Defect.CONTACT_ATTACHMENT):
        Verify.response(attached).is_refused()
