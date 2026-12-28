"""UI tests of the Toolshop forgot-password page."""

import pytest

from resources.messages import Check
from resources.names import Defect, UrlPattern
from resources.test_data.toolshop.forgot_password_page import READABLE_TEXT, REQUEST_ACCEPTED
from resources.test_data.toolshop.users_page import AccountFactory
from src.frontend.pages.toolshop.forgot_password_page import ForgotPasswordPage
from utilities.integrations.playwright_utils.playwright_browser import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications import ItemsVerifier, ResponseVerifier, ValueVerifier


@pytest.mark.prod_safe
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0023")
@pytest.mark.requirement("LOGIN-11")
def test_password_request_shows_a_readable_confirmation(
    network: BrowserNetwork, forgot_password_page: ForgotPasswordPage
) -> None:
    network.mock_json(UrlPattern.FORGOT, REQUEST_ACCEPTED)
    forgot_password_page.open()
    with network.expect_response(UrlPattern.FORGOT) as answer:
        forgot_password_page.request_password(AccountFactory().build().email)
    ResponseVerifier(answer.value).has_status(200)

    # Read once: the message fades out, and a check that retries would pass without it.
    confirmation = forgot_password_page.confirmation.text.strip()
    ValueVerifier(confirmation, Check.CONFIRMATION).differs_from("")
    with KnownDefect(Defect.LOGIN_CONFIRMATION):
        ItemsVerifier([confirmation]).all_match(
            lambda text: READABLE_TEXT.search(text) is not None, Check.READABLE
        )
