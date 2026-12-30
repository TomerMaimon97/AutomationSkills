"""Penetration tests against Toolshop message attachments.

Both send a message and attach a hostile file, so they are intrusive and run only on the
private copy.
"""

import pytest

from resources.test_data.toolshop.contact_page import (
    DISGUISED_PROGRAM,
    SAFE_STATUSES,
    TRAVERSAL_FILE,
    TRAVERSAL_SIGN,
)
from src.backend.types.toolshop.messages_page import Message
from src.backend.types.toolshop.users_page import SignedInCustomer
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0585")
def test_a_program_disguised_as_text_is_refused(
    toolshop: ToolshopManager, customer: SignedInCustomer, message: Message
) -> None:
    """Executable bytes under a .txt name are refused, without a server error."""
    refused = toolshop.api.messages.attach(message.id, DISGUISED_PROGRAM, customer.token)

    Verify.response(refused).has_status(400).hides_internals()


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0586")
def test_a_file_name_with_path_characters_cannot_escape(
    toolshop: ToolshopManager, customer: SignedInCustomer, message: Message
) -> None:
    """A file name that tries to climb out of the upload folder is refused or made safe, no leak."""
    response = toolshop.api.messages.attach(message.id, TRAVERSAL_FILE, customer.token)

    Verify.response(response).has_no_server_error().hides_internals()
    Verify.items(SAFE_STATUSES).includes(response.status)
    Verify.items(response.text()).excludes(TRAVERSAL_SIGN)
