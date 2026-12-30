"""Penetration tests against the Toolshop sign-in and its tokens.

Every test here forges or abuses credentials, so it is intrusive and runs only on the
private copy. The ``account`` owns the session; the ``other_customer`` is the victim.
"""

from collections.abc import Mapping

import pytest

from resources.messages import Check
from resources.test_data.toolshop.users_page import (
    COMMON_SIGNING_KEYS,
    HOSTILE_LOGINS,
    TOTP_GUESSES,
    WRONG_TOTP_CODE,
    AccountFactory,
)
from resources.types.toolshop.users_page import Account, TotpAccount
from src.backend.types.toolshop.users_page import AccessToken, SignedInCustomer, TotpChallenge
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.security.token_forger import TokenForger
from utilities.types.json import Json
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0572")
def test_a_forged_algorithm_token_is_refused(
    toolshop: ToolshopManager, session: AccessToken
) -> None:
    """A token that claims the 'none' algorithm, so it carries no signature, gives no access."""
    forger = TokenForger()
    forged = forger.none_algorithm(forger.claims_of(session.access_token))

    Verify.response(toolshop.api.users.me(forged)).has_status(401)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0573")
def test_a_tampered_token_is_refused(
    toolshop: ToolshopManager, session: AccessToken, other_customer: SignedInCustomer
) -> None:
    """Changing a valid token's subject but keeping its signature gives no access.

    Flow: take the account's own token, point it at another customer, and read the account.
    """
    tampered = TokenForger().with_changed_claims(session.access_token, {"sub": other_customer.id})

    refused = toolshop.api.users.me(tampered)

    Verify.response(refused).has_status(401)
    Verify.items(refused.text()).excludes(other_customer.account.email)


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0574")
def test_the_token_is_not_signed_with_a_weak_key(session: AccessToken) -> None:
    """None of a list of common signing keys verifies the shop's token."""
    forger = TokenForger()

    matched = [
        key for key in COMMON_SIGNING_KEYS if forger.is_signed_with(session.access_token, key)
    ]

    Verify.value(matched, Check.WEAK_KEY).equals([])


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0575")
@pytest.mark.parametrize("login", HOSTILE_LOGINS, ids=[case[0] for case in HOSTILE_LOGINS])
def test_hostile_or_wrong_typed_credentials_are_refused(
    toolshop: ToolshopManager, login: tuple[str, Mapping[str, Json]]
) -> None:
    """Injection and wrong-typed sign-in values are refused without a crash or a leak."""
    response = toolshop.api.users.sign_in_with(dict(login[1]))

    Verify.response(response).has_no_server_error().is_refused().hides_internals()


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.requires_feature("totp")
@pytest.mark.testcase("TC-0576")
def test_a_totp_code_cannot_be_guessed(
    toolshop: ToolshopManager, totp_account: TotpAccount
) -> None:
    """Repeated wrong two-step codes are each refused and never open the account.

    Flow: pass the password step, then send the same wrong code many times.
    """
    challenge = (
        Verify.response(toolshop.api.users.log_in(totp_account.account))
        .has_status(200)
        .fits(TotpChallenge)
    )

    for _ in range(TOTP_GUESSES):
        attempt = toolshop.api.users.log_in_with_code(challenge.access_token, WRONG_TOTP_CODE)
        Verify.response(attempt).has_no_server_error().is_refused()


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0577")
def test_forgot_password_does_not_reveal_which_emails_exist(
    toolshop: ToolshopManager, account: Account
) -> None:
    """The forgotten-password endpoint answers a known and an unknown email the same way."""
    known = toolshop.api.users.forgot_password(account)
    unknown = toolshop.api.users.forgot_password(AccountFactory().build())

    Verify.response(known).has_no_server_error()
    Verify.value(unknown.status, Check.STATUS).equals(known.status)
