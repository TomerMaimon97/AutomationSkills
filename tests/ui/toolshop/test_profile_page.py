"""UI tests of the Toolshop profile page."""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import Defect, UrlPattern
from resources.test_data.toolshop.account_page import (
    HOUSE_NUMBER,
    NEW_PHONE,
    PASSWORD_UPDATED,
    PROFILE_UPDATED,
    WRONG_CURRENT_PASSWORD,
)
from resources.test_data.toolshop.users_page import AccountFactory, PasswordFactory
from resources.types.toolshop.account_page import PasswordChange
from resources.types.toolshop.users_page import Account
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.users_page import (
    AccessToken,
    Customer,
    FullProfile,
    SignedInCustomer,
)
from src.pages.toolshop_pages import ToolshopPages
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def customer_with_house_number(toolshop_api: ToolshopApi) -> SignedInCustomer:
    """Register and sign in a new customer whose address has a house number."""
    account = AccountFactory().build()
    account = replace(account, address=replace(account.address, house_number=HOUSE_NUMBER))
    new = Verify.response(toolshop_api.users.register(account)).has_status(201).fits(Customer)
    session = Verify.response(toolshop_api.users.log_in(account)).has_status(200).fits(AccessToken)
    return SignedInCustomer(id=new.id, account=account, token=session.access_token)


@pytest.mark.smoke
@pytest.mark.requires_feature("users", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0163")
@pytest.mark.requirement("ACCOUNT-02")
def test_changed_phone_number_is_kept(toolshop: ToolshopPages, account: Account) -> None:
    toolshop.profile.open()
    Verify.element(toolshop.profile.phone, Check.PHONE).has_value(account.phone)

    toolshop.profile.save_phone(NEW_PHONE)

    Verify.element(toolshop.profile.profile_message, Check.CONFIRMATION).has_texts(
        [PROFILE_UPDATED]
    )
    toolshop.page.reload()
    Verify.element(toolshop.profile.phone, Check.PHONE).has_value(NEW_PHONE)


@pytest.mark.private_only
@pytest.mark.requires_feature("users", "current_frontend")
@pytest.mark.testcase("TC-0164")
@pytest.mark.requirement("ACCOUNT-03")
def test_saving_the_profile_keeps_the_other_details(
    toolshop_api: ToolshopApi, toolshop: ToolshopPages, customer_with_house_number: SignedInCustomer
) -> None:
    customer = customer_with_house_number
    before = (
        Verify.response(toolshop_api.users.me(customer.token)).has_status(200).fits(FullProfile)
    )
    Verify.value(before.address.house_number, Check.HOUSE_NUMBER).equals(HOUSE_NUMBER)
    toolshop.login.open()
    toolshop.login.use_session(customer.token)
    toolshop.profile.open()
    Verify.element(toolshop.profile.phone, Check.PHONE).has_value(customer.account.phone)

    toolshop.profile.save_phone(NEW_PHONE)

    Verify.element(toolshop.profile.profile_message, Check.CONFIRMATION).has_texts(
        [PROFILE_UPDATED]
    )
    after = Verify.response(toolshop_api.users.me(customer.token)).has_status(200).fits(FullProfile)
    kept = replace(after, address=replace(after.address, house_number=HOUSE_NUMBER))
    Verify.value(kept, Check.PROFILE_DETAILS).equals(replace(before, phone=NEW_PHONE))
    # Any other number would be a new problem, not the known one.
    Verify.items((HOUSE_NUMBER, None, "")).includes(after.address.house_number)
    with KnownDefect(Defect.ACCOUNT_HOUSE_NUMBER):
        Verify.value(after.address.house_number, Check.HOUSE_NUMBER).equals(HOUSE_NUMBER)


@pytest.mark.security
@pytest.mark.requires_feature("users", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0167")
@pytest.mark.requirement("ACCOUNT-05")
def test_wrong_current_password_is_refused(
    toolshop_api: ToolshopApi, toolshop: ToolshopPages, network: BrowserNetwork, account: Account
) -> None:
    new = PasswordFactory().build()
    change = PasswordChange(current=PasswordFactory().build(), new=new, confirmation=new)
    toolshop.profile.open()
    Verify.element(toolshop.profile.email, Check.EMAIL_FIELD).has_value(account.email)

    with network.expect_response(UrlPattern.CHANGE_PASSWORD) as answer:
        toolshop.profile.change_password(change)

    Verify.response(answer.value).is_refused()
    message = Verify.element(toolshop.profile.password_message, Check.ERROR).is_visible()
    message.contains_text(WRONG_CURRENT_PASSWORD)
    Verify.page(toolshop.page).is_at(toolshop.profile.path)
    Verify.response(toolshop_api.users.log_in(account)).has_status(200).fits(AccessToken)


@pytest.mark.security
@pytest.mark.requires_feature("users", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0169")
@pytest.mark.requirement("ACCOUNT-07", "ACCOUNT-08")
def test_only_the_new_password_signs_in_after_a_change(
    toolshop_api: ToolshopApi, toolshop: ToolshopPages, network: BrowserNetwork, account: Account
) -> None:
    changed = replace(account, password=PasswordFactory().build())
    change = PasswordChange(
        current=account.password, new=changed.password, confirmation=changed.password
    )
    toolshop.profile.open()
    Verify.element(toolshop.profile.email, Check.EMAIL_FIELD).has_value(account.email)

    # The page shows the message for five seconds. It then loads again, and asks for a sign-in.
    with network.expect_request(UrlPattern.PROFILE_PAGE):
        with network.expect_response(UrlPattern.CHANGE_PASSWORD) as answer:
            toolshop.profile.change_password(change)
        Verify.response(answer.value).is_successful()
        Verify.element(toolshop.profile.password_message, Check.CONFIRMATION).has_texts(
            [PASSWORD_UPDATED]
        )

    Verify.page(toolshop.page).is_at(toolshop.login.path)
    Verify.response(toolshop_api.users.log_in(account)).has_status(401)
    Verify.response(toolshop_api.users.log_in(changed)).has_status(200).fits(AccessToken)
