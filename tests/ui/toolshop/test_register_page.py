"""UI tests of the Toolshop register page.

Tests marked ``prod_safe`` register nobody: every request that could change the shop is stopped,
and fails the test.
"""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.names import Defect, UrlPattern
from resources.test_data.toolshop.checkout_page import MOCKED_ADDRESS
from resources.test_data.toolshop.home_page import SERVER_ERROR
from resources.test_data.toolshop.invoices_page import HOUSE_NUMBER
from resources.test_data.toolshop.register_page import (
    EMAIL_TAKEN,
    MISSING_DETAILS,
    PASSWORDS_REFUSED_BY_FORM,
    WRONG_DETAILS,
)
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.register_page import RegisterField, WrongDetail
from resources.types.toolshop.users_page import Account, BrokenPassword
from src.backend.types.toolshop.users_page import AccessToken, FullProfile
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0150")
def test_registering_opens_the_login_page(toolshop: ToolshopManager, new_account: Account) -> None:
    """A new customer can register, and sign in with the new account.

    Flow: fill in the form, wait for the address lookup, register, then sign in through the API.
    """
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(new_account.address.street)

    with toolshop.network.expect_response(UrlPattern.REGISTER) as answer:
        toolshop.ui.register.submit()

    Verify.response(answer.value).has_status(201)
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)
    Verify.response(toolshop.api.users.log_in(new_account)).has_status(200).fits(AccessToken)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0152")
def test_empty_form_names_every_field(toolshop: ToolshopManager) -> None:
    """An empty form names every missing field, and registers nobody."""
    # Stops and records every request that would change the shop.
    stopped = toolshop.network.allow_only((), toolshop.environment)
    toolshop.ui.register.open()

    toolshop.ui.register.submit()

    Verify.element(toolshop.ui.register.errors, Check.FORM_ERRORS).has_count(len(RegisterField))
    for missing in MISSING_DETAILS:
        Verify.element(toolshop.ui.register.error(missing.field), Check.FORM_ERRORS).contains_text(
            missing.message
        )
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.register.path)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.requires_feature("postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0154")
def test_shop_says_that_the_email_is_taken(
    toolshop: ToolshopManager, account: Account, new_account: Account
) -> None:
    """An email address that is in use is refused with a clear message.

    Flow: fill in the form with the address of another account, submit it, check the message.
    """
    second = replace(new_account, email=account.email)
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(second, HOUSE_NUMBER)
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(second.address.street)

    with toolshop.network.expect_response(UrlPattern.REGISTER) as answer:
        toolshop.ui.register.submit()

    Verify.response(answer.value).has_status(409)
    Verify.element(toolshop.ui.register.refusal, Check.ERROR).has_texts([EMAIL_TAKEN])
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.register.path)


@pytest.mark.requires_feature("postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0159")
@pytest.mark.parametrize(
    ("broken", "wrong_text", "defect"),
    PASSWORDS_REFUSED_BY_FORM,
    ids=[broken.name for broken, *_ in PASSWORDS_REFUSED_BY_FORM],
)
def test_form_states_the_password_rule_that_was_broken(
    toolshop: ToolshopManager, broken: BrokenPassword, wrong_text: str, defect: Defect
) -> None:
    """The form names the password rule that was broken, and registers nobody.

    Flow: fill in a correct form with one bad password, submit it, check the only error.
    """
    # Stops and records every request that would change the shop.
    stopped = toolshop.network.allow_only((), toolshop.environment)
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(
        replace(AccountFactory().build(), password=broken.password), MOCKED_ADDRESS.house_number
    )
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(MOCKED_ADDRESS.street)

    toolshop.ui.register.submit()

    error = Verify.element(
        toolshop.ui.register.error(RegisterField.PASSWORD), Check.ERROR
    ).is_visible()
    Verify.element(toolshop.ui.register.errors, Check.FORM_ERRORS).has_count(1)
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.register.path)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])
    # Known bug: the form names another rule. Any other text would be a new problem.
    error.contains_text(wrong_text)
    with KnownDefect(defect):
        error.contains_text(broken.rule)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0160")
@pytest.mark.parametrize("wrong", WRONG_DETAILS, ids=[wrong.field for wrong in WRONG_DETAILS])
def test_form_names_a_badly_formed_detail(toolshop: ToolshopManager, wrong: WrongDetail) -> None:
    """The form names the one detail that is badly formed, and registers nobody.

    Flow: fill in a correct form, spoil one field, submit it, check the only error.
    """
    # Stops and records every request that would change the shop.
    stopped = toolshop.network.allow_only((), toolshop.environment)
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(AccountFactory().build(), MOCKED_ADDRESS.house_number)
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(MOCKED_ADDRESS.street)
    toolshop.ui.register.enter(wrong.field, wrong.text)

    toolshop.ui.register.submit()

    Verify.element(toolshop.ui.register.error(wrong.field), Check.ERROR).has_texts([wrong.message])
    Verify.element(toolshop.ui.register.errors, Check.FORM_ERRORS).has_count(1)
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.register.path)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.requires_feature("postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0189")
def test_registration_keeps_every_detail(toolshop: ToolshopManager, new_account: Account) -> None:
    """The new account holds every detail that was typed in the form.

    Flow: register on the page, sign in through the API, compare the profile with the form.
    """
    address = replace(new_account.address, house_number=HOUSE_NUMBER)
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(address.street)
    Verify.element(toolshop.ui.register.city, Check.CITY).has_value(address.city)
    Verify.element(toolshop.ui.register.state, Check.STATE).has_value(address.state)

    toolshop.ui.register.submit()

    Verify.page(toolshop.ui.page).is_at(toolshop.ui.login.path)

    session = (
        Verify.response(toolshop.api.users.log_in(new_account)).has_status(200).fits(AccessToken)
    )
    own = (
        Verify.response(toolshop.api.users.me(session.access_token))
        .has_status(200)
        .fits(FullProfile)
    )

    # The house number has a known bug, so it is left out here and checked at the end.
    kept = replace(own, address=replace(own.address, house_number=HOUSE_NUMBER))
    Verify.value(kept, Check.PROFILE_DETAILS).equals(
        FullProfile(
            id=own.id,
            first_name=new_account.first_name,
            last_name=new_account.last_name,
            email=new_account.email,
            phone=new_account.phone,
            dob=new_account.dob.isoformat(),
            address=address,
        )
    )

    # Any other number would be a new problem, not the known one.
    Verify.items((HOUSE_NUMBER, None, "")).includes(own.address.house_number)
    # Known bug: the house number is not stored.
    with KnownDefect(Defect.REGISTER_HOUSE_NUMBER):
        Verify.value(own.address.house_number, Check.HOUSE_NUMBER).equals(HOUSE_NUMBER)


@pytest.mark.requires_feature("postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0190")
def test_form_says_that_the_server_failed(toolshop: ToolshopManager) -> None:
    """When the server fails, the form keeps what was typed and shows an error.

    Flow: mock a server error, submit a correct form, then check the page and the message.
    """
    account = AccountFactory().build()
    toolshop.network.mock_json(UrlPattern.REGISTER, SERVER_ERROR, status=500)
    toolshop.network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.ui.register.open()
    toolshop.ui.register.fill_in(account, MOCKED_ADDRESS.house_number)
    Verify.element(toolshop.ui.register.street, Check.STREET).has_value(MOCKED_ADDRESS.street)

    with toolshop.network.expect_response(UrlPattern.REGISTER) as answer:
        toolshop.ui.register.submit()

    Verify.response(answer.value).has_status(500)
    Verify.page(toolshop.ui.page).is_at(toolshop.ui.register.path)
    Verify.element(toolshop.ui.register.email, Check.EMAIL_FIELD).has_value(account.email)
    # Known bug: the page shows no message.
    with KnownDefect(Defect.REGISTER_SERVER_ERROR):
        Verify.element(toolshop.ui.register.refusal, Check.ERROR).is_visible()
        Verify.value(toolshop.ui.register.refusal.text.strip(), Check.ERROR).differs_from("")
