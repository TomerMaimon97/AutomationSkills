"""API tests of the rules behind the Toolshop register page."""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.test_data.toolshop.register_page import (
    ACCEPTED_LENGTHS,
    ANOTHER_PASSWORD_NEEDED,
    BROKEN_PASSWORDS,
    EMAIL_TAKEN,
    LEAKED_PASSWORD,
    NAME_LIMITS,
)
from resources.test_data.toolshop.users_page import AccountFactory
from resources.types.toolshop.users_page import Account, AccountField, BrokenPassword
from src.backend.pages.toolshop_api import ToolshopApi
from src.backend.types.toolshop.users_page import AccessToken, Customer
from utilities.verifications.verify import Verify


def verify_can_sign_in(toolshop_api: ToolshopApi, account: Account) -> None:
    """Verify that an account signs in, and shows the name and email it was registered with."""
    session = Verify.response(toolshop_api.users.log_in(account)).has_status(200).fits(AccessToken)
    own = (
        Verify.response(toolshop_api.users.me(session.access_token)).has_status(200).fits(Customer)
    )
    with Verify.softly() as soft:
        soft.equal(own.first_name, account.first_name, Check.FIRST_NAME)
        soft.equal(own.last_name, account.last_name, Check.LAST_NAME)
        soft.equal(own.email, account.email, Check.EMAIL)


@pytest.mark.smoke
@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0151")
@pytest.mark.requirement("REGISTER-02", "REGISTER-03")
def test_new_account_can_sign_in_and_its_password_is_not_returned(
    toolshop_api: ToolshopApi,
) -> None:
    account = AccountFactory().build()

    registered = toolshop_api.users.register(account)

    Verify.response(registered).has_status(201).hides_password(account.password)
    verify_can_sign_in(toolshop_api, account)


@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0153")
@pytest.mark.requirement("REGISTER-05", "REGISTER-06")
@pytest.mark.parametrize("in_upper_case", [False, True], ids=["same email", "in upper case"])
def test_registered_email_is_refused(
    toolshop_api: ToolshopApi, account: Account, in_upper_case: bool
) -> None:
    email = account.email.upper() if in_upper_case else account.email
    second = replace(AccountFactory().build(), email=email)

    refused = toolshop_api.users.register(second)

    Verify.response(refused).has_status(409).refuses_only("email", EMAIL_TAKEN)
    Verify.response(toolshop_api.users.log_in(account)).has_status(200).fits(AccessToken)
    Verify.response(toolshop_api.users.log_in(second)).has_status(401)


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0155")
@pytest.mark.requirement("REGISTER-07", "REGISTER-08")
@pytest.mark.parametrize("broken", BROKEN_PASSWORDS, ids=[case.name for case in BROKEN_PASSWORDS])
def test_password_that_breaks_a_rule_is_refused(
    toolshop_api: ToolshopApi, broken: BrokenPassword
) -> None:
    valid = AccountFactory().build()

    refused = toolshop_api.users.register(replace(valid, password=broken.password))

    Verify.response(refused).has_status(422).refuses_only(AccountField.PASSWORD, broken.rule)
    # The email is still free, so the refused account was not stored.
    Verify.response(toolshop_api.users.register(valid)).has_status(201)


@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0156")
@pytest.mark.requirement("REGISTER-07", "REGISTER-15")
@pytest.mark.parametrize(("field", "length"), ACCEPTED_LENGTHS)
def test_values_at_their_limits_are_accepted(
    toolshop_api: ToolshopApi, field: AccountField, length: int
) -> None:
    account = AccountFactory().with_length(AccountFactory().build(), field, length)

    Verify.response(toolshop_api.users.register(account)).has_status(201)

    verify_can_sign_in(toolshop_api, account)


@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0157")
@pytest.mark.requirement("REGISTER-15")
@pytest.mark.parametrize(("field", "limit"), NAME_LIMITS)
def test_name_over_its_limit_is_refused(
    toolshop_api: ToolshopApi, field: AccountField, limit: int
) -> None:
    account = AccountFactory().with_length(AccountFactory().build(), field, limit + 1)

    refused = toolshop_api.users.register(account)

    Verify.response(refused).has_status(422).refuses_only(field, str(limit))


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0158")
@pytest.mark.requirement("REGISTER-09")
def test_leaked_password_is_refused(toolshop_api: ToolshopApi) -> None:
    account = replace(AccountFactory().build(), password=LEAKED_PASSWORD)

    refused = toolshop_api.users.register(account)

    # A 201 here can mean that the API has no internet, because it asks a public list.
    Verify.response(refused).has_status(422).refuses_only(
        AccountField.PASSWORD, ANOTHER_PASSWORD_NEEDED
    )
