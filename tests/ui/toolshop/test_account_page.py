"""UI tests of the Toolshop account pages."""

import pytest

from resources.messages import Check
from resources.names import Defect
from src.backend.types.toolshop.users_page import AccessToken
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.testcase("TC-0019")
@pytest.mark.usefixtures("signed_in")
def test_account_needs_a_new_sign_in_after_signing_out(toolshop: ToolshopManager) -> None:
    toolshop.ui.account.open()
    toolshop.ui.account.sign_out()
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)

    toolshop.ui.account.open()

    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)
    Verify.element(toolshop.ui.login.password, Check.PASSWORD_FIELD).is_visible()


@pytest.mark.security
@pytest.mark.testcase("TC-0020")
@pytest.mark.usefixtures("signed_in")
def test_signing_out_in_the_shop_invalidates_the_token(
    toolshop: ToolshopManager, session: AccessToken
) -> None:
    toolshop.ui.account.open()
    Verify.response(toolshop.api.users.me(session.access_token)).has_status(200)

    toolshop.ui.account.sign_out()
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)

    after = toolshop.api.users.me(session.access_token)
    with KnownDefect(Defect.LOGIN_SIGN_OUT):
        Verify.response(after).has_status(401)
