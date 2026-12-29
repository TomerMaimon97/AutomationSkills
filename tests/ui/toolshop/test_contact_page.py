"""UI tests of the Toolshop contact page.

Tests marked ``prod_safe`` send nothing: every request that could change the shop is stopped,
and fails the test.
"""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import ApiPath, Defect, UrlPattern
from resources.test_data.toolshop.checkout_page import EMAIL_INVALID
from resources.test_data.toolshop.contact_page import (
    ALL_MISSING,
    BAD_EMAILS,
    EMPTY_TEXT_FILE,
    FILES_REFUSED_BY_SHOP,
    GREETING,
    LOG_FILE,
    MESSAGE_SENT,
    MOCKED_MESSAGE,
    ONLY_TXT,
    SHORTEST_TEXT,
    SHOWN_START,
    TEXT_TOO_SHORT,
    ContactMessageFactory,
)
from resources.types.toolshop.contact_page import MessageStatus, RefusedFile
from resources.types.toolshop.invoices_page import Guest
from src.backend.types.toolshop.messages_page import GuestMessage, MessageList
from src.backend.types.toolshop.users_page import SignedInCustomer
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0178")
def test_guest_can_send_a_message(toolshop: ToolshopManager, guest: Guest) -> None:
    """A guest can send a message, and the shop receives exactly what was typed."""
    message = ContactMessageFactory().build()
    toolshop.ui.contact.open()
    toolshop.ui.contact.enter_sender(guest)
    toolshop.ui.contact.enter_message(message)

    with toolshop.network.expect_response(UrlPattern.MESSAGES) as answer:
        toolshop.ui.contact.send()

    received = Verify.response(answer.value).has_status(200).fits(GuestMessage)
    Verify.value(received, Check.SENT_MESSAGE).equals(
        GuestMessage(
            id=received.id,
            name=guest.full_name,
            email=guest.email,
            subject=message.subject,
            message=message.text,
        )
    )
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])


@pytest.mark.requires_feature("current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0179")
def test_signed_in_customer_finds_the_sent_message(
    toolshop: ToolshopManager, customer: SignedInCustomer
) -> None:
    """A signed-in customer sends a message without typing their details, and finds it later.

    Flow: check that the form knows the customer, send a message, open the list of messages.
    """
    message = ContactMessageFactory().build()
    toolshop.ui.contact.open()
    # The shop knows the customer, so it does not ask for a name or email address.
    greeting = GREETING.format(name=customer.account.full_name)
    Verify.element(toolshop.ui.contact.greeting, Check.GREETING).contains_text(greeting)
    Verify.element(toolshop.ui.contact.first_name, Check.NAME_FIELD).has_count(0)
    Verify.element(toolshop.ui.contact.last_name, Check.NAME_FIELD).has_count(0)
    Verify.element(toolshop.ui.contact.email, Check.EMAIL_FIELD).has_count(0)

    toolshop.ui.contact.enter_message(message)
    toolshop.ui.contact.send()

    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])
    # The account lists the message as new, with the start of its text.
    toolshop.ui.messages.open()
    Verify.element(toolshop.ui.messages.rows, Check.MESSAGES).has_count(1)
    Verify.element(toolshop.ui.messages.subjects, Check.MESSAGE_SUBJECT).has_texts(
        [message.subject]
    )
    Verify.element(toolshop.ui.messages.texts, Check.MESSAGE_TEXT).contains_text(
        message.text[:SHOWN_START]
    )
    Verify.element(toolshop.ui.messages.statuses, Check.MESSAGE_STATUS).has_texts(
        [MessageStatus.NEW]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0180")
@pytest.mark.parametrize("is_empty", [True, False], ids=["empty form", "badly formed email"])
def test_form_names_the_fields_to_correct(
    toolshop: ToolshopManager, guest: Guest, is_empty: bool
) -> None:
    """The form names each missing or badly formed field, and sends nothing.

    Flow: send an empty form, or one with a bad email address, then check the errors.
    """
    # Stops and records every request that would change the shop.
    stopped = toolshop.network.allow_only((), toolshop.environment)
    toolshop.ui.contact.open()
    if not is_empty:
        toolshop.ui.contact.enter_sender(replace(guest, email=BAD_EMAILS[0].email))
        toolshop.ui.contact.enter_message(ContactMessageFactory().build())

    toolshop.ui.contact.send()

    expected = ALL_MISSING if is_empty else [EMAIL_INVALID]
    Verify.element(toolshop.ui.contact.errors, Check.FORM_ERRORS).has_texts(expected)
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0564")
def test_form_needs_a_message_of_50_characters(toolshop: ToolshopManager, guest: Guest) -> None:
    """A message of 49 characters is refused, and one of 50 is sent.

    Flow: send a message that is one character too short, then one of the shortest allowed length.
    """
    # Stops and records every request that would change the shop.
    stopped = toolshop.network.allow_only((), toolshop.environment)
    toolshop.ui.contact.open()
    toolshop.ui.contact.enter_sender(guest)
    toolshop.ui.contact.enter_message(ContactMessageFactory().build(SHORTEST_TEXT - 1))

    toolshop.ui.contact.send()

    Verify.element(toolshop.ui.contact.errors, Check.FORM_ERRORS).has_texts([TEXT_TOO_SHORT])
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])

    # Mocked only now, because a mock would hide that the first message was sent.
    toolshop.network.mock_json(UrlPattern.MESSAGES, MOCKED_MESSAGE)
    accepted = ContactMessageFactory().build(SHORTEST_TEXT)
    # A new form, because this is about the limit, and TC-0565 about correcting a message.
    toolshop.ui.contact.open()
    toolshop.ui.contact.enter_sender(guest)
    toolshop.ui.contact.enter_message(accepted)
    with toolshop.network.expect_request(UrlPattern.MESSAGES) as sent:
        toolshop.ui.contact.send()

    Verify.request(sent.value).sends(accepted.as_json())
    Verify.element(toolshop.ui.contact.errors, Check.FORM_ERRORS).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0565")
def test_corrected_message_is_sent_with_one_click(toolshop: ToolshopManager, guest: Guest) -> None:
    """After correcting a message that was too short, one click sends it.

    Flow: send a message that is too short, correct it, click once more, then count what was sent.
    """
    stopped = toolshop.network.allow_only((), toolshop.environment)
    sent = toolshop.network.record_changes(toolshop.environment.api_url or "")
    toolshop.network.mock_json(UrlPattern.MESSAGES, MOCKED_MESSAGE)
    toolshop.ui.contact.open()
    toolshop.ui.contact.enter_sender(guest)
    toolshop.ui.contact.enter_message(ContactMessageFactory().build(SHORTEST_TEXT - 1))
    toolshop.ui.contact.send()
    Verify.element(toolshop.ui.contact.errors, Check.FORM_ERRORS).has_texts([TEXT_TOO_SHORT])

    toolshop.ui.contact.enter_message(ContactMessageFactory().build(SHORTEST_TEXT))
    toolshop.ui.contact.send()

    Verify.element(toolshop.ui.contact.errors, Check.FORM_ERRORS).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])
    # Known bug: the click after a correction is lost, so nothing is sent.
    with KnownDefect(Defect.CONTACT_LOST_CLICK):
        Verify.value(sent, Check.SENT_CHANGES).equals([f"POST {ApiPath.MESSAGES}"])
    # Counts once the defect is gone and the block above is removed.
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])


@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0184")
def test_message_can_be_sent_with_an_empty_text_file(
    toolshop: ToolshopManager, guest: Guest
) -> None:
    """An empty text file can be attached, and goes to the message it belongs to.

    Flow: fill in the form, attach the file, send, then match the upload with the new message.
    """
    toolshop.ui.contact.open()
    toolshop.ui.contact.enter_sender(guest)
    toolshop.ui.contact.enter_message(ContactMessageFactory().build())
    toolshop.ui.contact.attach(EMPTY_TEXT_FILE)

    with (
        toolshop.network.expect_response(UrlPattern.MESSAGE_ATTACHMENT) as attached,
        toolshop.network.expect_response(UrlPattern.MESSAGES) as sent,
    ):
        toolshop.ui.contact.send()

    message = Verify.response(sent.value).has_status(200).fits(GuestMessage)
    Verify.response(attached.value).has_status(200)
    # The API accepts a file for any ID, so its answer does not show that this was the right one.
    Verify.items(attached.value.url).includes(
        ApiPath.MESSAGE_ATTACHMENT.format(message_id=message.id)
    )
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0185")
@pytest.mark.parametrize(
    "case", FILES_REFUSED_BY_SHOP, ids=[case.name for case in FILES_REFUSED_BY_SHOP]
)
def test_shop_refuses_a_wrong_file_before_sending(
    toolshop: ToolshopManager, guest: Guest, case: RefusedFile
) -> None:
    """The form refuses a wrong file with the reason, and sends nothing."""
    # Stops and records every request that would change the shop.
    stopped = toolshop.network.allow_only((), toolshop.environment)
    toolshop.ui.contact.open()
    toolshop.ui.contact.enter_sender(guest)
    toolshop.ui.contact.enter_message(ContactMessageFactory().build())
    toolshop.ui.contact.attach(case.file)

    toolshop.ui.contact.send()

    Verify.element(toolshop.ui.contact.errors, Check.FORM_ERRORS).has_texts([case.reason])
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.private_only
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0187")
def test_refused_attachment_leaves_no_message(
    toolshop: ToolshopManager, customer: SignedInCustomer
) -> None:
    """When the attachment is refused, no message is stored.

    Flow: send a message with a log file, check the refusal, then read the messages in the API.
    """
    message = ContactMessageFactory().build()
    toolshop.ui.contact.open()
    # Wait until the shop knows the customer, so the message belongs to the account.
    greeting = GREETING.format(name=customer.account.full_name)
    Verify.element(toolshop.ui.contact.greeting, Check.GREETING).contains_text(greeting)
    toolshop.ui.contact.enter_message(message)
    toolshop.ui.contact.attach(LOG_FILE)

    toolshop.ui.contact.send()

    Verify.element(toolshop.ui.contact.refusal, Check.ERROR).is_visible().contains_text(ONLY_TXT)
    Verify.element(toolshop.ui.contact.confirmation, Check.THANK_YOU).has_count(0)
    listed = Verify.response(toolshop.api.messages.list_own(customer.token)).has_status(200)
    texts = [stored.message for stored in listed.fits(MessageList).data]
    # Any other list would be a new problem, not the known one.
    Verify.items(([], [message.text])).includes(texts)
    # Known bug: the message is stored although the page reports a failure.
    with KnownDefect(Defect.CONTACT_REFUSED_FILE):
        Verify.value(texts, Check.MESSAGES).equals([])
