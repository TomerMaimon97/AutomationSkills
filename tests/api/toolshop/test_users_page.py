"""API tests of the Toolshop users page."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.users_page import (
    LOCKED,
    SESSION_RANGE,
    SESSION_SECONDS,
    UNAUTHORIZED,
    AccountFactory,
)
from resources.types.toolshop.users_page import Account, TotpAccount
from src.backend.types.toolshop.users_page import (
    AccessToken,
    Customer,
    RequestResult,
    SignInError,
    TotpChallenge,
)
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.security.totp import TotpGenerator
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.testcase("TC-0015")
def test_wrong_password_and_unknown_email_get_the_same_answer(
    toolshop: ToolshopManager, account: Account
) -> None:
    """A failed sign-in does not reveal whether the email address has an account."""
    wrong_password = toolshop.api.users.log_in(AccountFactory().with_wrong_password(account))
    unknown_email = toolshop.api.users.log_in(AccountFactory().build())

    refusal = Verify.response(wrong_password).has_status(401).fits(SignInError)
    Verify.response(unknown_email).has_status(401)
    Verify.value(refusal.error, Check.ERROR).equals(UNAUTHORIZED)
    Verify.value(unknown_email.text(), Check.BODY).equals(wrong_password.text())


@pytest.mark.security
@pytest.mark.testcase("TC-0016")
def test_locked_account_refuses_the_right_password(
    toolshop: ToolshopManager, account: Account
) -> None:
    """After three wrong passwords, the account stays locked for the right one too.

    Flow: fail three times, sign in correctly, ask for a new password, then sign in once more.
    """
    wrong = AccountFactory().with_wrong_password(account)
    for _ in range(3):
        Verify.response(toolshop.api.users.log_in(wrong)).has_status(401)

    locked = Verify.response(toolshop.api.users.log_in(account)).has_status(423).fits(SignInError)
    Verify.value(locked.error, Check.ERROR).equals(LOCKED)

    # Asking for a new password must not unlock the account.
    reset = Verify.response(toolshop.api.users.forgot_password(account)).has_status(200)
    Verify.value(reset.fits(RequestResult).success, Check.SUCCESS).equals(expected=True)
    # The request replaced the password, so an unlocked account would answer 401 here.
    still_locked = (
        Verify.response(toolshop.api.users.log_in(account)).has_status(423).fits(SignInError)
    )
    Verify.value(still_locked.error, Check.ERROR).equals(LOCKED)


@pytest.mark.testcase("TC-0017")
def test_successful_sign_in_resets_the_failure_count(
    toolshop: ToolshopManager, account: Account
) -> None:
    """A successful sign-in sets the count of failures back to zero.

    Flow: fail twice and then sign in, two times in a row.
    """
    wrong = AccountFactory().with_wrong_password(account)
    # Four failures in all: without a new count, the account would be locked by the second round.
    for _ in range(2):
        for _ in range(2):
            Verify.response(toolshop.api.users.log_in(wrong)).has_status(401)
        Verify.response(toolshop.api.users.log_in(account)).has_status(200).fits(AccessToken)


@pytest.mark.security
@pytest.mark.testcase("TC-0018")
def test_access_token_is_issued_for_300_seconds(
    toolshop: ToolshopManager, account: Account
) -> None:
    """A session lasts five minutes, both in the answer and in the token itself."""
    response = toolshop.api.users.log_in(account)

    session = Verify.response(response).has_status(200).fits(AccessToken)
    Verify.value(session.expires_in, Check.EXPIRES_IN).equals(SESSION_SECONDS)
    Verify.items(SESSION_RANGE).includes(session.lifetime)


@pytest.mark.security
@pytest.mark.testcase("TC-0021")
def test_api_logout_invalidates_the_token(toolshop: ToolshopManager, account: Account) -> None:
    """After signing out through the API, the token no longer works.

    Flow: use the token, sign out, use it again, and check that the refusal reveals nothing.
    """
    session = Verify.response(toolshop.api.users.log_in(account)).has_status(200).fits(AccessToken)
    before = (
        Verify.response(toolshop.api.users.me(session.access_token)).has_status(200).fits(Customer)
    )
    Verify.value(before.email, Check.EMAIL).equals(account.email)

    Verify.response(toolshop.api.users.log_out(session.access_token)).has_status(200)

    after = toolshop.api.users.me(session.access_token)
    Verify.response(after).has_status(401)
    Verify.items(after.text()).excludes(account.email)


@pytest.mark.security
@pytest.mark.requires_feature("totp")
@pytest.mark.testcase("TC-0024")
def test_password_alone_does_not_open_an_account_with_totp(
    toolshop: ToolshopManager, totp_account: TotpAccount
) -> None:
    """With two-step sign-in, the password alone gives no access to the account.

    Flow: sign in with the password, try the token that comes back, then complete it with a code.
    """
    response = toolshop.api.users.log_in(totp_account.account)

    challenge = Verify.response(response).has_status(200).fits(TotpChallenge)
    Verify.value(challenge.requires_totp, Check.REQUIRES_TOTP).equals(expected=True)

    refused = toolshop.api.users.me(challenge.access_token)
    Verify.response(refused).has_status(401)
    Verify.items(refused.text()).excludes(totp_account.account.email)

    # The token is real: with a code, it completes the sign-in.
    code = TotpGenerator(totp_account.secret).code()
    completed = toolshop.api.users.log_in_with_code(challenge.access_token, code)
    Verify.response(completed).has_status(200).fits(AccessToken)


@pytest.mark.requires_feature("totp")
@pytest.mark.testcase("TC-0027")
def test_totp_sign_in_resets_the_failure_count(
    toolshop: ToolshopManager, totp_account: TotpAccount
) -> None:
    """A sign-in with a code sets the count of failures back to zero.

    Flow: fail twice, sign in with a code, fail once more, then check that signing in works.
    """
    account = totp_account.account
    wrong = AccountFactory().with_wrong_password(account)
    for _ in range(2):
        Verify.response(toolshop.api.users.log_in(wrong)).has_status(401)

    challenge = (
        Verify.response(toolshop.api.users.log_in(account)).has_status(200).fits(TotpChallenge)
    )
    code = TotpGenerator(totp_account.secret).code()
    completed = toolshop.api.users.log_in_with_code(challenge.access_token, code)
    Verify.response(completed).has_status(200).fits(AccessToken)

    Verify.response(toolshop.api.users.log_in(wrong)).has_status(401)
    signed_in = toolshop.api.users.log_in(account)
    # Known bug: the earlier failures still count, so the account is locked.
    with KnownDefect(Defect.LOGIN_TOTP_COUNT):
        Verify.response(signed_in).has_status(200)
