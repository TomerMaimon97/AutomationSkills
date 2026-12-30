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
from src.backend.types.toolshop.users_page import (
    AccessToken,
    Customer,
    FullProfile,
    SignedInCustomer,
)
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def customer_with_house_number(toolshop: ToolshopManager) -> SignedInCustomer:
    """Register and sign in a new customer whose address has a house number."""
    account = AccountFactory().build()
    account = replace(account, address=replace(account.address, house_number=HOUSE_NUMBER))
    new = Verify.response(toolshop.api.users.register(account)).has_status(201).fits(Customer)
    session = Verify.response(toolshop.api.users.log_in(account)).has_status(200).fits(AccessToken)
    return SignedInCustomer(id=new.id, account=account, token=session.access_token)


@pytest.mark.smoke
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0163")
def test_changed_phone_number_is_kept(toolshop: ToolshopManager, account: Account) -> None:
    """A changed phone number is still there after the page is loaded again."""
    toolshop.ui.profile.open()
    Verify.element(toolshop.ui.profile.phone, Check.PHONE).has_value(account.phone)

    toolshop.ui.profile.save_phone(NEW_PHONE)

    Verify.element(toolshop.ui.profile.profile_message, Check.CONFIRMATION).has_texts(
        [PROFILE_UPDATED]
    )

    toolshop.ui.page.reload()
    Verify.element(toolshop.ui.profile.phone, Check.PHONE).has_value(NEW_PHONE)


@pytest.mark.private_only
@pytest.mark.testcase("TC-0164")
def test_saving_the_profile_keeps_the_other_details(
    toolshop: ToolshopManager, customer_with_house_number: SignedInCustomer
) -> None:
    """Saving a new phone number changes nothing else in the profile.

    Flow: read the profile in the API, change the phone number on the page, read it again, compare.
    """
    customer = customer_with_house_number
    before = (
        Verify.response(toolshop.api.users.me(customer.token)).has_status(200).fits(FullProfile)
    )
    Verify.value(before.address.house_number, Check.HOUSE_NUMBER).equals(HOUSE_NUMBER)

    toolshop.ui.login.open()
    toolshop.ui.login.use_session(customer.token)
    toolshop.ui.profile.open()
    Verify.element(toolshop.ui.profile.phone, Check.PHONE).has_value(customer.account.phone)

    toolshop.ui.profile.save_phone(NEW_PHONE)

    Verify.element(toolshop.ui.profile.profile_message, Check.CONFIRMATION).has_texts(
        [PROFILE_UPDATED]
    )

    after = Verify.response(toolshop.api.users.me(customer.token)).has_status(200).fits(FullProfile)
    # The house number has a known bug, so it is left out here and checked at the end.
    kept = replace(after, address=replace(after.address, house_number=HOUSE_NUMBER))
    Verify.value(kept, Check.PROFILE_DETAILS).equals(replace(before, phone=NEW_PHONE))

    # Any other number would be a new problem, not the known one.
    Verify.items((HOUSE_NUMBER, None, "")).includes(after.address.house_number)
    # Known bug: saving the profile loses the house number.
    with KnownDefect(Defect.ACCOUNT_HOUSE_NUMBER):
        Verify.value(after.address.house_number, Check.HOUSE_NUMBER).equals(HOUSE_NUMBER)


@pytest.mark.security
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0167")
def test_wrong_current_password_is_refused(toolshop: ToolshopManager, account: Account) -> None:
    """A password cannot be changed without the right current one.

    Flow: enter a wrong current password, check the refusal, then sign in with the old password.
    """
    new = PasswordFactory().build()
    change = PasswordChange(current=PasswordFactory().build(), new=new, confirmation=new)
    toolshop.ui.profile.open()
    Verify.element(toolshop.ui.profile.email, Check.EMAIL_FIELD).has_value(account.email)

    with toolshop.network.expect_response(UrlPattern.CHANGE_PASSWORD) as answer:
        toolshop.ui.profile.change_password(change)

    Verify.response(answer.value).is_refused()
    message = Verify.element(toolshop.ui.profile.password_message, Check.ERROR).is_visible()
    message.contains_text(WRONG_CURRENT_PASSWORD)
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.profile.path)
    # The old password still works, so nothing was changed.
    Verify.response(toolshop.api.users.log_in(account)).has_status(200).fits(AccessToken)


@pytest.mark.security
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0169")
def test_only_the_new_password_signs_in_after_a_change(
    toolshop: ToolshopManager, account: Account
) -> None:
    """After a password change, only the new password works.

    Flow: change it on the page, wait until the shop signs out, then try both passwords in the API.
    """
    changed = replace(account, password=PasswordFactory().build())
    change = PasswordChange(
        current=account.password, new=changed.password, confirmation=changed.password
    )
    toolshop.ui.profile.open()
    Verify.element(toolshop.ui.profile.email, Check.EMAIL_FIELD).has_value(account.email)

    # The page shows the message for five seconds. It then loads again, and asks for a sign-in.
    with toolshop.network.expect_request(UrlPattern.PROFILE_PAGE):
        with toolshop.network.expect_response(UrlPattern.CHANGE_PASSWORD) as answer:
            toolshop.ui.profile.change_password(change)
        Verify.response(answer.value).is_successful()
        Verify.element(toolshop.ui.profile.password_message, Check.CONFIRMATION).has_texts(
            [PASSWORD_UPDATED]
        )

    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)
    Verify.response(toolshop.api.users.log_in(account)).has_status(401)
    Verify.response(toolshop.api.users.log_in(changed)).has_status(200).fits(AccessToken)
