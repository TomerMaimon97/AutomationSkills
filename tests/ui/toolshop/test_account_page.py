"""UI tests of the Toolshop account pages."""

import pytest

from resources.messages import Check
from resources.names import Defect
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.users_page import AccessToken
from src.pages.toolshop_pages import ToolshopPages
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0019")
@pytest.mark.requirement("LOGIN-07")
@pytest.mark.usefixtures("signed_in")
def test_account_needs_a_new_sign_in_after_signing_out(toolshop: ToolshopPages) -> None:
    toolshop.account.open()
    toolshop.account.sign_out()
    Verify.page(toolshop.page).is_at(toolshop.login.path)

    toolshop.account.open()

    Verify.page(toolshop.page).is_at(toolshop.login.path)
    Verify.element(toolshop.login.password, Check.PASSWORD_FIELD).is_visible()


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0020")
@pytest.mark.requirement("LOGIN-08")
@pytest.mark.usefixtures("signed_in")
def test_signing_out_in_the_shop_invalidates_the_token(
    toolshop: ToolshopPages, session: AccessToken, toolshop_api: ToolshopApi
) -> None:
    toolshop.account.open()
    Verify.response(toolshop_api.users.me(session.access_token)).has_status(200)

    toolshop.account.sign_out()
    Verify.page(toolshop.page).is_at(toolshop.login.path)

    after = toolshop_api.users.me(session.access_token)
    with KnownDefect(Defect.LOGIN_SIGN_OUT):
        Verify.response(after).has_status(401)
