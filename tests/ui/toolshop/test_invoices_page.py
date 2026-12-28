"""UI tests of the Toolshop invoices page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.account_page import MOCKED_CUSTOMER
from resources.test_data.toolshop.invoices_page import INVOICES_TITLE, NO_INVOICES
from resources.test_data.toolshop.login_page import EXPIRED_SESSION, VALID_SESSION
from src.frontend.pages.toolshop.invoices_page import InvoicesPage
from src.frontend.pages.toolshop.login_page import LoginPage
from src.shared.types.environment import Environment
from utilities.integrations.playwright_utils.playwright_browser import BrowserNetwork
from utilities.verifications import (
    ElementVerifier,
    PageVerifier,
    RequestVerifier,
)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("users", "invoices")
@pytest.mark.testcase("TC-0022")
@pytest.mark.requirement("LOGIN-10")
def test_expired_session_is_renewed_without_signing_in(
    network: BrowserNetwork,
    environment: Environment,
    login_page: LoginPage,
    invoices_page: InvoicesPage,
) -> None:
    invoices = UrlPattern.INVOICES.format(api=environment.api_url)
    network.mock_json(UrlPattern.REFRESH, VALID_SESSION.as_json())
    network.mock_json(UrlPattern.ME, MOCKED_CUSTOMER)
    network.mock_json(invoices, NO_INVOICES)
    login_page.open()
    login_page.use_session(EXPIRED_SESSION.token)

    with network.expect_request(invoices) as request:
        invoices_page.open()

    RequestVerifier(request.value).carries_token(VALID_SESSION.token)
    ElementVerifier(invoices_page.title, Check.PAGE_TITLE).has_texts([INVOICES_TITLE])
    PageVerifier(invoices_page.page).is_at(InvoicesPage.path)
