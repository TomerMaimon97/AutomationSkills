"""UI tests of the Toolshop forgot-password page."""

import pytest

from resources.messages import Check
from resources.names import Defect, UrlPattern
from resources.test_data.toolshop.forgot_password_page import READABLE_TEXT, REQUEST_ACCEPTED
from resources.test_data.toolshop.users_page import AccountFactory
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0023")
def test_password_request_shows_a_readable_confirmation(toolshop: ToolshopManager) -> None:
    """Asking for a new password shows a confirmation that a person can read.

    Flow: ask for a new password with a mocked answer, then read the message once.
    """
    # Mocked, so that no real request for a password is sent.
    toolshop.network.mock_json(UrlPattern.FORGOT, REQUEST_ACCEPTED)
    toolshop.ui.forgot_password.open()
    with toolshop.network.expect_response(UrlPattern.FORGOT) as answer:
        toolshop.ui.forgot_password.request_password(AccountFactory().build().email)
    Verify.response(answer.value).has_status(200)

    # Read once: the message fades out, and a check that retries would pass without it.
    confirmation = toolshop.ui.forgot_password.confirmation.text.strip()
    Verify.value(confirmation, Check.CONFIRMATION).differs_from("")
    # Known bug: the page shows the name of the text instead of the text itself.
    with KnownDefect(Defect.LOGIN_CONFIRMATION):
        Verify.items([confirmation]).all_match(READABLE_TEXT, Check.READABLE)
