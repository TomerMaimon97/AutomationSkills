"""UI tests of the Toolshop invoices page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.account_page import MOCKED_CUSTOMER
from resources.test_data.toolshop.invoices_page import INVOICES_TITLE, NO_INVOICES
from resources.test_data.toolshop.login_page import EXPIRED_SESSION, VALID_SESSION
from src.pages.toolshop_pages import ToolshopPages
from src.shared.types.environment import Environment
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.requires_feature("users", "invoices")
@pytest.mark.testcase("TC-0022")
@pytest.mark.requirement("LOGIN-10")
def test_expired_session_is_renewed_without_signing_in(
    network: BrowserNetwork, environment: Environment, toolshop: ToolshopPages
) -> None:
    invoices = UrlPattern.INVOICES.format(api=environment.api_url)
    network.mock_json(UrlPattern.REFRESH, VALID_SESSION.as_json())
    network.mock_json(UrlPattern.ME, MOCKED_CUSTOMER)
    network.mock_json(invoices, NO_INVOICES)
    toolshop.login.open()
    toolshop.login.use_session(EXPIRED_SESSION.token)

    with network.expect_request(invoices) as request:
        toolshop.invoices.open()

    Verify.request(request.value).carries_token(VALID_SESSION.token)
    Verify.element(toolshop.invoices.title, Check.PAGE_TITLE).has_texts([INVOICES_TITLE])
    Verify.page(toolshop.page).is_at(toolshop.invoices.path)
