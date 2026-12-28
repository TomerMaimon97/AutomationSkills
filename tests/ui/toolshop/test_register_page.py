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
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.users_page import AccessToken, FullProfile
from src.pages.toolshop_pages import ToolshopPages
from src.shared.types.environment import Environment
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("users", "postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0150")
@pytest.mark.requirement("REGISTER-01")
def test_registering_opens_the_login_page(
    toolshop_api: ToolshopApi,
    toolshop: ToolshopPages,
    network: BrowserNetwork,
    new_account: Account,
) -> None:
    toolshop.register.open()
    toolshop.register.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(toolshop.register.street, Check.STREET).has_value(new_account.address.street)

    with network.expect_response(UrlPattern.REGISTER) as answer:
        toolshop.register.submit()

    Verify.response(answer.value).has_status(201)
    Verify.page(toolshop.page).is_at(toolshop.login.path)
    Verify.response(toolshop_api.users.log_in(new_account)).has_status(200).fits(AccessToken)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("users", "current_frontend")
@pytest.mark.testcase("TC-0152")
@pytest.mark.requirement("REGISTER-04")
def test_empty_form_names_every_field(
    toolshop: ToolshopPages, network: BrowserNetwork, environment: Environment
) -> None:
    stopped = network.allow_only((), environment)
    toolshop.register.open()

    toolshop.register.submit()

    Verify.element(toolshop.register.errors, Check.FORM_ERRORS).has_count(len(RegisterField))
    for name, message in MISSING_DETAILS.items():
        Verify.element(toolshop.register.error(name), Check.FORM_ERRORS).contains_text(message)
    Verify.page(toolshop.page).is_at(toolshop.register.path)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.requires_feature("users", "postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0154")
@pytest.mark.requirement("REGISTER-05")
def test_shop_says_that_the_email_is_taken(
    toolshop: ToolshopPages, network: BrowserNetwork, account: Account, new_account: Account
) -> None:
    second = replace(new_account, email=account.email)
    toolshop.register.open()
    toolshop.register.fill_in(second, HOUSE_NUMBER)
    Verify.element(toolshop.register.street, Check.STREET).has_value(second.address.street)

    with network.expect_response(UrlPattern.REGISTER) as answer:
        toolshop.register.submit()

    Verify.response(answer.value).has_status(409)
    Verify.element(toolshop.register.refusal, Check.ERROR).has_texts([EMAIL_TAKEN])
    Verify.page(toolshop.page).is_at(toolshop.register.path)


@pytest.mark.requires_feature("users", "postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0159")
@pytest.mark.requirement("REGISTER-10")
@pytest.mark.parametrize(
    ("broken", "wrong_text", "defect"),
    PASSWORDS_REFUSED_BY_FORM,
    ids=[broken.name for broken, *_ in PASSWORDS_REFUSED_BY_FORM],
)
def test_form_states_the_password_rule_that_was_broken(  # noqa: PLR0913, PLR0917 - fixtures
    toolshop: ToolshopPages,
    network: BrowserNetwork,
    environment: Environment,
    broken: BrokenPassword,
    wrong_text: str,
    defect: Defect,
) -> None:
    stopped = network.allow_only((), environment)
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.register.open()
    toolshop.register.fill_in(
        replace(AccountFactory().build(), password=broken.password), MOCKED_ADDRESS.house_number
    )
    Verify.element(toolshop.register.street, Check.STREET).has_value(MOCKED_ADDRESS.street)

    toolshop.register.submit()

    error = Verify.element(
        toolshop.register.error(RegisterField.PASSWORD), Check.ERROR
    ).is_visible()
    Verify.element(toolshop.register.errors, Check.FORM_ERRORS).has_count(1)
    Verify.page(toolshop.page).is_at(toolshop.register.path)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])
    error.contains_text(wrong_text)
    with KnownDefect(defect):
        error.contains_text(broken.rule)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("users", "postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0160")
@pytest.mark.requirement("REGISTER-14")
@pytest.mark.parametrize("wrong", WRONG_DETAILS, ids=[wrong.field for wrong in WRONG_DETAILS])
def test_form_names_a_badly_formed_detail(
    toolshop: ToolshopPages, network: BrowserNetwork, environment: Environment, wrong: WrongDetail
) -> None:
    stopped = network.allow_only((), environment)
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.register.open()
    toolshop.register.fill_in(AccountFactory().build(), MOCKED_ADDRESS.house_number)
    Verify.element(toolshop.register.street, Check.STREET).has_value(MOCKED_ADDRESS.street)
    toolshop.register.enter(wrong.field, wrong.text)

    toolshop.register.submit()

    Verify.element(toolshop.register.error(wrong.field), Check.ERROR).has_texts([wrong.message])
    Verify.element(toolshop.register.errors, Check.FORM_ERRORS).has_count(1)
    Verify.page(toolshop.page).is_at(toolshop.register.path)
    Verify.value(stopped, Check.STOPPED_CHANGES).equals([])


@pytest.mark.requires_feature("users", "postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0189")
@pytest.mark.requirement("REGISTER-17")
def test_registration_keeps_every_detail(
    toolshop_api: ToolshopApi, toolshop: ToolshopPages, new_account: Account
) -> None:
    address = replace(new_account.address, house_number=HOUSE_NUMBER)
    toolshop.register.open()
    toolshop.register.fill_in(new_account, HOUSE_NUMBER)
    Verify.element(toolshop.register.street, Check.STREET).has_value(address.street)
    Verify.element(toolshop.register.city, Check.CITY).has_value(address.city)
    Verify.element(toolshop.register.state, Check.STATE).has_value(address.state)

    toolshop.register.submit()

    Verify.page(toolshop.page).is_at(toolshop.login.path)
    session = (
        Verify.response(toolshop_api.users.log_in(new_account)).has_status(200).fits(AccessToken)
    )
    own = (
        Verify.response(toolshop_api.users.me(session.access_token))
        .has_status(200)
        .fits(FullProfile)
    )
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
    with KnownDefect(Defect.REGISTER_HOUSE_NUMBER):
        Verify.value(own.address.house_number, Check.HOUSE_NUMBER).equals(HOUSE_NUMBER)


@pytest.mark.requires_feature("users", "postcode_lookup", "current_frontend")
@pytest.mark.testcase("TC-0190")
@pytest.mark.requirement("REGISTER-18")
def test_form_says_that_the_server_failed(toolshop: ToolshopPages, network: BrowserNetwork) -> None:
    account = AccountFactory().build()
    network.mock_json(UrlPattern.REGISTER, SERVER_ERROR, status=500)
    network.mock_json(UrlPattern.POSTCODE_LOOKUP, MOCKED_ADDRESS.as_json())
    toolshop.register.open()
    toolshop.register.fill_in(account, MOCKED_ADDRESS.house_number)
    Verify.element(toolshop.register.street, Check.STREET).has_value(MOCKED_ADDRESS.street)

    with network.expect_response(UrlPattern.REGISTER) as answer:
        toolshop.register.submit()

    Verify.response(answer.value).has_status(500)
    Verify.page(toolshop.page).is_at(toolshop.register.path)
    Verify.element(toolshop.register.email, Check.EMAIL_FIELD).has_value(account.email)
    with KnownDefect(Defect.REGISTER_SERVER_ERROR):
        Verify.element(toolshop.register.refusal, Check.ERROR).is_visible()
        Verify.value(toolshop.register.refusal.text.strip(), Check.ERROR).differs_from("")
