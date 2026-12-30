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
from src.backend.types.toolshop.users_page import AccessToken, Customer
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.security
@pytest.mark.testcase("TC-0151")
def test_new_account_can_sign_in_and_its_password_is_not_returned(
    toolshop: ToolshopManager,
) -> None:
    """A new account can sign in, and the answer to the registration does not hold its password.

    Flow: register, look for the password in the answer, sign in, compare the account.
    """
    account = AccountFactory().build()

    registered = toolshop.api.users.register(account)

    Verify.response(registered).has_status(201).hides_password(account.password)

    signed_in = Verify.response(toolshop.api.users.log_in(account)).has_status(200)
    token = signed_in.fits(AccessToken).access_token
    own = Verify.response(toolshop.api.users.me(token)).has_status(200).fits(Customer)
    with Verify.softly() as soft:
        soft.equal(own.first_name, account.first_name, Check.FIRST_NAME)
        soft.equal(own.last_name, account.last_name, Check.LAST_NAME)
        soft.equal(own.email, account.email, Check.EMAIL)


@pytest.mark.testcase("TC-0153")
@pytest.mark.parametrize("in_upper_case", [False, True], ids=["same email", "in upper case"])
def test_registered_email_is_refused(
    toolshop: ToolshopManager, account: Account, in_upper_case: bool
) -> None:
    """An email address can be registered only once, also when it is written in upper case.

    Flow: register the address again, then check that only the first account can sign in.
    """
    email = account.email.upper() if in_upper_case else account.email
    second = replace(AccountFactory().build(), email=email)

    refused = toolshop.api.users.register(second)

    Verify.response(refused).has_status(409).refuses_only("email", EMAIL_TAKEN)

    Verify.response(toolshop.api.users.log_in(account)).has_status(200).fits(AccessToken)
    Verify.response(toolshop.api.users.log_in(second)).has_status(401)


@pytest.mark.security
@pytest.mark.testcase("TC-0155")
@pytest.mark.parametrize("broken", BROKEN_PASSWORDS, ids=[case.name for case in BROKEN_PASSWORDS])
def test_password_that_breaks_a_rule_is_refused(
    toolshop: ToolshopManager, broken: BrokenPassword
) -> None:
    """A password that breaks a rule is refused with that rule, and no account is stored."""
    valid = AccountFactory().build()

    refused = toolshop.api.users.register(replace(valid, password=broken.password))

    Verify.response(refused).has_status(422).refuses_only(AccountField.PASSWORD, broken.rule)

    # The email is still free, so the refused account was not stored.
    Verify.response(toolshop.api.users.register(valid)).has_status(201)


@pytest.mark.testcase("TC-0156")
@pytest.mark.parametrize(("field", "length"), ACCEPTED_LENGTHS)
def test_values_at_their_limits_are_accepted(
    toolshop: ToolshopManager, field: AccountField, length: int
) -> None:
    """A value of exactly the longest or shortest allowed length is accepted and kept.

    Flow: register with the value, sign in, compare the account.
    """
    account = AccountFactory().with_length(AccountFactory().build(), field, length)

    Verify.response(toolshop.api.users.register(account)).has_status(201)

    signed_in = Verify.response(toolshop.api.users.log_in(account)).has_status(200)
    token = signed_in.fits(AccessToken).access_token
    own = Verify.response(toolshop.api.users.me(token)).has_status(200).fits(Customer)
    with Verify.softly() as soft:
        soft.equal(own.first_name, account.first_name, Check.FIRST_NAME)
        soft.equal(own.last_name, account.last_name, Check.LAST_NAME)
        soft.equal(own.email, account.email, Check.EMAIL)


@pytest.mark.testcase("TC-0157")
@pytest.mark.parametrize(("field", "limit"), NAME_LIMITS)
def test_name_over_its_limit_is_refused(
    toolshop: ToolshopManager, field: AccountField, limit: int
) -> None:
    """A name that is one character too long is refused, and the answer states the limit."""
    account = AccountFactory().with_length(AccountFactory().build(), field, limit + 1)

    refused = toolshop.api.users.register(account)

    Verify.response(refused).has_status(422).refuses_only(field, str(limit))


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.testcase("TC-0158")
def test_leaked_password_is_refused(toolshop: ToolshopManager) -> None:
    """A password that is known from a data leak is refused."""
    account = replace(AccountFactory().build(), password=LEAKED_PASSWORD)

    refused = toolshop.api.users.register(account)

    # A 201 here can mean that the API has no internet, because it asks a public list.
    Verify.response(refused).has_status(422).refuses_only(
        AccountField.PASSWORD, ANOTHER_PASSWORD_NEEDED
    )
