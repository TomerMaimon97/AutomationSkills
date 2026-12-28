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
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.messages_page import GuestMessage, MessageList
from src.backend.types.toolshop.users_page import SignedInCustomer
from src.pages.toolshop_pages import ToolshopPages
from src.shared.types.environment import Environment
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("messages", "current_frontend")
@pytest.mark.testcase("TC-0178")
@pytest.mark.requirement("CONTACT-01")
def test_guest_can_send_a_message(
    toolshop: ToolshopPages, network: BrowserNetwork, guest: Guest
) -> None:
    message = ContactMessageFactory().build()
    toolshop.contact.open()
    toolshop.contact.enter_sender(guest)
    toolshop.contact.enter_message(message)

    with network.expect_response(UrlPattern.MESSAGES) as answer:
        toolshop.contact.send()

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
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])


@pytest.mark.requires_feature("users", "messages", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0179")
@pytest.mark.requirement("CONTACT-02", "CONTACT-03")
def test_signed_in_customer_finds_the_sent_message(
    toolshop: ToolshopPages, customer: SignedInCustomer
) -> None:
    message = ContactMessageFactory().build()
    toolshop.contact.open()
    greeting = GREETING.format(name=customer.account.full_name)
    Verify.element(toolshop.contact.greeting, Check.GREETING).contains_text(greeting)
    Verify.element(toolshop.contact.first_name, Check.NAME_FIELD).has_count(0)
    Verify.element(toolshop.contact.last_name, Check.NAME_FIELD).has_count(0)
    Verify.element(toolshop.contact.email, Check.EMAIL_FIELD).has_count(0)

    toolshop.contact.enter_message(message)
    toolshop.contact.send()

    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])
    toolshop.messages.open()
    Verify.element(toolshop.messages.rows, Check.MESSAGES).has_count(1)
    Verify.element(toolshop.messages.subjects, Check.MESSAGE_SUBJECT).has_texts([message.subject])
    Verify.element(toolshop.messages.texts, Check.MESSAGE_TEXT).contains_text(
        message.text[:SHOWN_START]
    )
    Verify.element(toolshop.messages.statuses, Check.MESSAGE_STATUS).has_texts([MessageStatus.NEW])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("messages", "current_frontend")
@pytest.mark.testcase("TC-0180")
@pytest.mark.requirement("CONTACT-04", "CONTACT-05")
@pytest.mark.parametrize("is_empty", [True, False], ids=["empty form", "badly formed email"])
def test_form_names_the_fields_to_correct(
    toolshop: ToolshopPages,
    network: BrowserNetwork,
    environment: Environment,
    guest: Guest,
    is_empty: bool,
) -> None:
    stopped = network.allow_only((), environment)
    toolshop.contact.open()
    if not is_empty:
        toolshop.contact.enter_sender(replace(guest, email=BAD_EMAILS[0]))
        toolshop.contact.enter_message(ContactMessageFactory().build())

    toolshop.contact.send()

    expected = ALL_MISSING if is_empty else [EMAIL_INVALID]
    Verify.element(toolshop.contact.errors, Check.FORM_ERRORS).has_texts(expected)
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("messages", "current_frontend")
@pytest.mark.testcase("TC-0564")
@pytest.mark.requirement("CONTACT-06")
def test_form_needs_a_message_of_50_characters(
    toolshop: ToolshopPages, network: BrowserNetwork, environment: Environment, guest: Guest
) -> None:
    stopped = network.allow_only((), environment)
    toolshop.contact.open()
    toolshop.contact.enter_sender(guest)
    toolshop.contact.enter_message(ContactMessageFactory().build(SHORTEST_TEXT - 1))

    toolshop.contact.send()

    Verify.element(toolshop.contact.errors, Check.FORM_ERRORS).has_texts([TEXT_TOO_SHORT])
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])

    # Mocked only now, because a mock would hide that the first message was sent.
    network.mock_json(UrlPattern.MESSAGES, MOCKED_MESSAGE)
    accepted = ContactMessageFactory().build(SHORTEST_TEXT)
    # A new form, because this is about the limit, and TC-0565 about correcting a message.
    toolshop.contact.open()
    toolshop.contact.enter_sender(guest)
    toolshop.contact.enter_message(accepted)
    with network.expect_request(UrlPattern.MESSAGES) as sent:
        toolshop.contact.send()

    Verify.request(sent.value).sends(accepted.as_json())
    Verify.element(toolshop.contact.errors, Check.FORM_ERRORS).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("messages", "current_frontend")
@pytest.mark.testcase("TC-0565")
@pytest.mark.requirement("CONTACT-01", "CONTACT-06")
def test_corrected_message_is_sent_with_one_click(
    toolshop: ToolshopPages, network: BrowserNetwork, environment: Environment, guest: Guest
) -> None:
    stopped = network.allow_only((), environment)
    sent = network.record_changes(environment.api_url or "")
    network.mock_json(UrlPattern.MESSAGES, MOCKED_MESSAGE)
    toolshop.contact.open()
    toolshop.contact.enter_sender(guest)
    toolshop.contact.enter_message(ContactMessageFactory().build(SHORTEST_TEXT - 1))
    toolshop.contact.send()
    Verify.element(toolshop.contact.errors, Check.FORM_ERRORS).has_texts([TEXT_TOO_SHORT])

    toolshop.contact.enter_message(ContactMessageFactory().build(SHORTEST_TEXT))
    toolshop.contact.send()

    Verify.element(toolshop.contact.errors, Check.FORM_ERRORS).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])
    with KnownDefect(Defect.CONTACT_LOST_CLICK):
        Verify.value(sent, Check.SENT_CHANGES).equals([f"POST {ApiPath.MESSAGES}"])
    # Counts once the defect is gone and the block above is removed.
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])


@pytest.mark.requires_feature("messages", "current_frontend")
@pytest.mark.testcase("TC-0184")
@pytest.mark.requirement("CONTACT-09")
def test_message_can_be_sent_with_an_empty_text_file(
    toolshop: ToolshopPages, network: BrowserNetwork, guest: Guest
) -> None:
    toolshop.contact.open()
    toolshop.contact.enter_sender(guest)
    toolshop.contact.enter_message(ContactMessageFactory().build())
    toolshop.contact.attach(EMPTY_TEXT_FILE)

    with (
        network.expect_response(UrlPattern.MESSAGE_ATTACHMENT) as attached,
        network.expect_response(UrlPattern.MESSAGES) as sent,
    ):
        toolshop.contact.send()

    message = Verify.response(sent.value).has_status(200).fits(GuestMessage)
    Verify.response(attached.value).has_status(200)
    # The API accepts a file for any ID, so its answer does not show that this was the right one.
    Verify.items(attached.value.url).includes(
        ApiPath.MESSAGE_ATTACHMENT.format(message_id=message.id)
    )
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_texts([MESSAGE_SENT])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("messages", "current_frontend")
@pytest.mark.testcase("TC-0185")
@pytest.mark.requirement("CONTACT-10", "CONTACT-11")
@pytest.mark.parametrize(
    "case", FILES_REFUSED_BY_SHOP, ids=[case.name for case in FILES_REFUSED_BY_SHOP]
)
def test_shop_refuses_a_wrong_file_before_sending(
    toolshop: ToolshopPages,
    network: BrowserNetwork,
    environment: Environment,
    guest: Guest,
    case: RefusedFile,
) -> None:
    stopped = network.allow_only((), environment)
    toolshop.contact.open()
    toolshop.contact.enter_sender(guest)
    toolshop.contact.enter_message(ContactMessageFactory().build())
    toolshop.contact.attach(case.file)

    toolshop.contact.send()

    Verify.element(toolshop.contact.errors, Check.FORM_ERRORS).has_texts([case.reason])
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_count(0)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.private_only
@pytest.mark.requires_feature("users", "messages", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0187")
@pytest.mark.requirement("CONTACT-12")
def test_refused_attachment_leaves_no_message(
    toolshop: ToolshopPages, toolshop_api: ToolshopApi, customer: SignedInCustomer
) -> None:
    message = ContactMessageFactory().build()
    toolshop.contact.open()
    greeting = GREETING.format(name=customer.account.full_name)
    Verify.element(toolshop.contact.greeting, Check.GREETING).contains_text(greeting)
    toolshop.contact.enter_message(message)
    toolshop.contact.attach(LOG_FILE)

    toolshop.contact.send()

    Verify.element(toolshop.contact.refusal, Check.ERROR).is_visible().contains_text(ONLY_TXT)
    Verify.element(toolshop.contact.confirmation, Check.THANK_YOU).has_count(0)
    listed = Verify.response(toolshop_api.messages.list_own(customer.token)).has_status(200)
    texts = [stored.message for stored in listed.fits(MessageList).data]
    # Any other list would be a new problem, not the known one.
    Verify.items(([], [message.text])).includes(texts)
    with KnownDefect(Defect.CONTACT_REFUSED_FILE):
        Verify.value(texts, Check.MESSAGES).equals([])
