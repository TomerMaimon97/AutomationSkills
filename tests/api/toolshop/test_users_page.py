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
from src.backend.pages.toolshop.users_page import UsersPage
from src.backend.types.toolshop.users_page import (
    AccessToken,
    Customer,
    RequestResult,
    SignInError,
    TotpChallenge,
)
from utilities.known_defect import KnownDefect
from utilities.totp import TotpGenerator
from utilities.verifications import ItemsVerifier, ResponseVerifier, ValueVerifier


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0015")
@pytest.mark.requirement("LOGIN-02")
def test_wrong_password_and_unknown_email_get_the_same_answer(
    users_page: UsersPage, account: Account
) -> None:
    wrong_password = users_page.log_in(AccountFactory().with_wrong_password(account))
    unknown_email = users_page.log_in(AccountFactory().build())

    refusal = ResponseVerifier(wrong_password).has_status(401).fits(SignInError)
    ResponseVerifier(unknown_email).has_status(401)
    ValueVerifier(refusal.error, Check.ERROR).equals(UNAUTHORIZED)
    ValueVerifier(unknown_email.text(), Check.BODY).equals(wrong_password.text())


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0016")
@pytest.mark.requirement("LOGIN-04", "LOGIN-06")
def test_locked_account_refuses_the_right_password(users_page: UsersPage, account: Account) -> None:
    wrong = AccountFactory().with_wrong_password(account)
    for _ in range(3):
        ResponseVerifier(users_page.log_in(wrong)).has_status(401)

    locked = ResponseVerifier(users_page.log_in(account)).has_status(423).fits(SignInError)
    ValueVerifier(locked.error, Check.ERROR).equals(LOCKED)

    reset = ResponseVerifier(users_page.forgot_password(account)).has_status(200)
    ValueVerifier(reset.fits(RequestResult).success, Check.SUCCESS).equals(expected=True)
    # The request replaced the password, so an unlocked account would answer 401 here.
    still_locked = ResponseVerifier(users_page.log_in(account)).has_status(423).fits(SignInError)
    ValueVerifier(still_locked.error, Check.ERROR).equals(LOCKED)


@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0017")
@pytest.mark.requirement("LOGIN-05")
def test_successful_sign_in_resets_the_failure_count(
    users_page: UsersPage, account: Account
) -> None:
    wrong = AccountFactory().with_wrong_password(account)
    for _ in range(2):
        for _ in range(2):
            ResponseVerifier(users_page.log_in(wrong)).has_status(401)
        ResponseVerifier(users_page.log_in(account)).has_status(200).fits(AccessToken)


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0018")
@pytest.mark.requirement("LOGIN-09")
def test_access_token_is_issued_for_300_seconds(users_page: UsersPage, account: Account) -> None:
    response = users_page.log_in(account)

    session = ResponseVerifier(response).has_status(200).fits(AccessToken)
    ValueVerifier(session.expires_in, Check.EXPIRES_IN).equals(SESSION_SECONDS)
    ItemsVerifier(SESSION_RANGE).includes(session.lifetime)


@pytest.mark.security
@pytest.mark.requires_feature("users")
@pytest.mark.testcase("TC-0021")
@pytest.mark.requirement("LOGIN-08")
def test_api_logout_invalidates_the_token(users_page: UsersPage, account: Account) -> None:
    session = ResponseVerifier(users_page.log_in(account)).has_status(200).fits(AccessToken)
    before = ResponseVerifier(users_page.me(session.access_token)).has_status(200).fits(Customer)
    ValueVerifier(before.email, Check.EMAIL).equals(account.email)

    ResponseVerifier(users_page.log_out(session.access_token)).has_status(200)

    after = users_page.me(session.access_token)
    ResponseVerifier(after).has_status(401)
    ItemsVerifier(after.text()).excludes(account.email)


@pytest.mark.security
@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0024")
@pytest.mark.requirement("LOGIN-15")
def test_password_alone_does_not_open_an_account_with_totp(
    users_page: UsersPage, totp_account: TotpAccount
) -> None:
    response = users_page.log_in(totp_account.account)

    challenge = ResponseVerifier(response).has_status(200).fits(TotpChallenge)
    ValueVerifier(challenge.requires_totp, Check.REQUIRES_TOTP).equals(expected=True)
    refused = users_page.me(challenge.access_token)
    ResponseVerifier(refused).has_status(401)
    ItemsVerifier(refused.text()).excludes(totp_account.account.email)
    # The token is real: with a code, it completes the sign-in.
    code = TotpGenerator(totp_account.secret).code()
    completed = users_page.log_in_with_code(challenge.access_token, code)
    ResponseVerifier(completed).has_status(200).fits(AccessToken)


@pytest.mark.requires_feature("users", "totp")
@pytest.mark.testcase("TC-0027")
@pytest.mark.requirement("LOGIN-05")
def test_totp_sign_in_resets_the_failure_count(
    users_page: UsersPage, totp_account: TotpAccount
) -> None:
    account = totp_account.account
    wrong = AccountFactory().with_wrong_password(account)
    for _ in range(2):
        ResponseVerifier(users_page.log_in(wrong)).has_status(401)

    challenge = ResponseVerifier(users_page.log_in(account)).has_status(200).fits(TotpChallenge)
    code = TotpGenerator(totp_account.secret).code()
    completed = users_page.log_in_with_code(challenge.access_token, code)
    ResponseVerifier(completed).has_status(200).fits(AccessToken)
    ResponseVerifier(users_page.log_in(wrong)).has_status(401)

    signed_in = users_page.log_in(account)
    with KnownDefect(Defect.LOGIN_TOTP_COUNT):
        ResponseVerifier(signed_in).has_status(200)
