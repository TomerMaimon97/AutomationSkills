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
from resources.types.toolshop.contact_page import RefusedFile
from resources.types.toolshop.invoices_page import Guest
from src.backend.pages.toolshop.messages_page import MessagesPage
from src.backend.types.toolshop.messages_page import AttachmentRefusal, Message, MessageList
from src.backend.types.toolshop.users_page import SignedInCustomer
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.requires_feature("messages")
@pytest.mark.testcase("TC-0181")
@pytest.mark.requirement("CONTACT-05", "CONTACT-14")
@pytest.mark.parametrize("email", BAD_EMAILS, ids=["badly formed", "empty"])
def test_guest_message_with_a_bad_email_is_refused(
    messages_page: MessagesPage, guest: Guest, email: str
) -> None:
    refused = messages_page.send_as_guest(ContactMessageFactory().build(), guest.full_name, email)

    Verify.response(refused).has_status(422).refuses_only("email", BAD_EMAIL)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("messages")
@pytest.mark.testcase("TC-0182")
@pytest.mark.requirement("CONTACT-14")
def test_guest_message_without_the_email_field_is_refused(
    messages_page: MessagesPage, guest: Guest
) -> None:
    message = ContactMessageFactory().build()
    # The same message with an email works, so only the missing one can cause what follows.
    accepted = messages_page.send_as_guest(message, guest.full_name, guest.email)
    Verify.response(accepted).has_status(200)

    refused = messages_page.send_as_guest(message, guest.full_name, None)

    Verify.items((422, 500)).includes(refused.status)
    if refused.status == 422:
        Verify.response(refused).refuses_only("email", "email")
    with KnownDefect(Defect.CONTACT_MISSING_EMAIL):
        Verify.response(refused).has_status(422)


@pytest.mark.requires_feature("users", "messages")
@pytest.mark.testcase("TC-0183")
@pytest.mark.requirement("CONTACT-08")
def test_message_length_limit_is_250(
    messages_page: MessagesPage, customer: SignedInCustomer
) -> None:
    longest = ContactMessageFactory().build(LONGEST_TEXT)
    too_long = ContactMessageFactory().build(LONGEST_TEXT + 1)

    Verify.response(messages_page.send(longest, customer.token)).has_status(200)
    refused = messages_page.send(too_long, customer.token)

    Verify.response(refused).has_status(422).refuses_only("message", str(LONGEST_TEXT))
    listed = Verify.response(messages_page.list_own(customer.token)).has_status(200)
    texts = [message.message for message in listed.fits(MessageList).data]
    Verify.value(texts, Check.MESSAGES).equals([longest.text])


@pytest.mark.security
@pytest.mark.requires_feature("users", "messages")
@pytest.mark.testcase("TC-0186")
@pytest.mark.requirement("CONTACT-10", "CONTACT-11")
@pytest.mark.parametrize("case", REFUSED_FILES, ids=[case.name for case in REFUSED_FILES])
def test_api_refuses_a_wrong_file(
    messages_page: MessagesPage, customer: SignedInCustomer, message: Message, case: RefusedFile
) -> None:
    refused = messages_page.attach(message.id, case.file, customer.token)

    refusal = Verify.response(refused).has_status(400).fits(AttachmentRefusal)
    Verify.items(" ".join(refusal.errors)).includes(case.reason)


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("users", "messages")
@pytest.mark.testcase("TC-0188")
@pytest.mark.requirement("CONTACT-13")
@pytest.mark.parametrize("is_guest", [True, False], ids=["guest", "another customer"])
def test_only_the_sender_can_attach_a_file(
    messages_page: MessagesPage,
    customer: SignedInCustomer,
    other_customer: SignedInCustomer,
    message: Message,
    is_guest: bool,
) -> None:
    own = messages_page.attach(message.id, EMPTY_TEXT_FILE, customer.token)
    Verify.response(own).has_status(200)

    token = None if is_guest else other_customer.token
    attached = messages_page.attach(message.id, EMPTY_TEXT_FILE, token)

    # Any other answer, such as an ended session, would say nothing about the access rule.
    Verify.items((200, 401, 403, 404) if is_guest else (200, 403, 404)).includes(attached.status)
    with KnownDefect(Defect.CONTACT_ATTACHMENT):
        Verify.response(attached).is_refused()
