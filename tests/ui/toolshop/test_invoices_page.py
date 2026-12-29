"""UI tests of the Toolshop invoices page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.account_page import MOCKED_CUSTOMER
from resources.test_data.toolshop.invoices_page import INVOICES_TITLE, NO_INVOICES
from resources.test_data.toolshop.login_page import EXPIRED_SESSION, VALID_SESSION
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0022")
def test_expired_session_is_renewed_without_signing_in(toolshop: ToolshopManager) -> None:
    """An expired session is renewed on its own, and the customer stays on the page.

    Flow: start with an expired session and mocked answers, open the invoices, check the new token.
    """
    invoices = UrlPattern.INVOICES.format(api=toolshop.environment.api_url)
    # Every answer is mocked, so the test needs no account and no session that really expires.
    toolshop.network.mock_json(UrlPattern.REFRESH, VALID_SESSION.as_json())
    toolshop.network.mock_json(UrlPattern.ME, MOCKED_CUSTOMER)
    toolshop.network.mock_json(invoices, NO_INVOICES)
    toolshop.ui.login.open()
    toolshop.ui.login.use_session(EXPIRED_SESSION.token)

    with toolshop.network.expect_request(invoices) as request:
        toolshop.ui.invoices.open()

    Verify.request(request.value).carries_token(VALID_SESSION.token)
    Verify.element(toolshop.ui.invoices.title, Check.PAGE_TITLE).has_texts([INVOICES_TITLE])
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.invoices.path)
