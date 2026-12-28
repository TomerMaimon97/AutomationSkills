"""The users page of the Toolshop API."""

from dataclasses import dataclass

import allure
from playwright.sync_api import APIRequestContext, APIResponse, Error

from resources.messages import Failure, Step
from resources.names import ApiPath
from resources.types.toolshop.users_page import Account
from utilities.types.json import Json


@dataclass(frozen=True, slots=True)
class UsersPage:
    """Calls about accounts and signing in. Tests decide what to check in the responses."""

    request: APIRequestContext

    def register(self, account: Account) -> APIResponse:
        """Create an account."""
        with allure.step(Step.REGISTER):
            return self._post(ApiPath.REGISTER, account.as_json())

    def log_in(self, account: Account) -> APIResponse:
        """Sign in with the account's email and password."""
        with allure.step(Step.LOG_IN):
            return self._post(ApiPath.LOGIN, {"email": account.email, "password": account.password})

    def log_in_with_code(self, token: str, code: str) -> APIResponse:
        """Complete a sign-in with a TOTP code and the token that the password gave."""
        with allure.step(Step.LOG_IN_WITH_CODE):
            return self._post(ApiPath.LOGIN, {"access_token": token, "totp": code})

    def me(self, token: str) -> APIResponse:
        """Read the account that a token belongs to."""
        with allure.step(Step.READ_ACCOUNT):
            return self._get(ApiPath.ME, token)

    def log_out(self, token: str) -> APIResponse:
        """Sign out, which should invalidate the token."""
        with allure.step(Step.LOG_OUT):
            return self._get(ApiPath.LOGOUT, token)

    def forgot_password(self, account: Account) -> APIResponse:
        """Request a new password. The shop replaces the old one at once."""
        with allure.step(Step.FORGOT):
            return self._post(ApiPath.FORGOT, {"email": account.email})

    def set_up_totp(self, token: str) -> APIResponse:
        """Get a TOTP secret. TOTP starts only after a code is verified."""
        with allure.step(Step.SET_UP_TOTP):
            return self._post(ApiPath.TOTP_SETUP, token=token)

    def verify_totp(self, token: str, code: str) -> APIResponse:
        """Turn TOTP on by sending a first code."""
        with allure.step(Step.VERIFY_TOTP):
            return self._post(
                ApiPath.TOTP_VERIFY, {"access_token": token, "totp": code}, token=token
            )

    def _get(self, path: ApiPath, token: str) -> APIResponse:
        return self._send("GET", path, None, token)

    def _post(self, path: ApiPath, data: Json = None, token: str | None = None) -> APIResponse:
        return self._send("POST", path, data, token)

    def _send(self, method: str, path: ApiPath, data: Json, token: str | None) -> APIResponse:
        """Send a request, and keep its headers out of the error if there is no answer."""
        headers = {"Authorization": f"Bearer {token}"} if token else None
        try:
            return self.request.fetch(path, method=method, headers=headers, data=data)
        except Error as error:
            # Playwright lists the headers, with the token, after the first line.
            reason = error.message.partition("\n")[0]
        raise ConnectionError(Failure.NO_ANSWER.format(method=method, path=path, reason=reason))
