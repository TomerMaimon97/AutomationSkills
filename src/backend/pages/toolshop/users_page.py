"""The users page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.users_page import Account
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class UsersPage:
    """Calls about accounts and signing in. Tests decide what to check in the responses."""

    api: ApiClient

    def register(self, account: Account) -> Response:
        """Create an account."""
        with AllureReport.step(Step.REGISTER):
            return self.api.post(ApiPath.REGISTER, account.as_json())

    def log_in(self, account: Account) -> Response:
        """Sign in with the account's email and password."""
        with AllureReport.step(Step.LOG_IN):
            return self.api.post(
                ApiPath.LOGIN, {"email": account.email, "password": account.password}
            )

    def log_in_with_code(self, token: str, code: str) -> Response:
        """Complete a sign-in with a TOTP code and the token that the password gave."""
        with AllureReport.step(Step.LOG_IN_WITH_CODE):
            return self.api.post(ApiPath.LOGIN, {"access_token": token, "totp": code})

    def me(self, token: str) -> Response:
        """Read the account that a token belongs to."""
        with AllureReport.step(Step.READ_ACCOUNT):
            return self.api.get(ApiPath.ME, token=token)

    def log_out(self, token: str) -> Response:
        """Sign out, which should invalidate the token."""
        with AllureReport.step(Step.LOG_OUT):
            return self.api.get(ApiPath.LOGOUT, token=token)

    def forgot_password(self, account: Account) -> Response:
        """Request a new password. The shop replaces the old one at once."""
        with AllureReport.step(Step.FORGOT):
            return self.api.post(ApiPath.FORGOT, {"email": account.email})

    def set_up_totp(self, token: str) -> Response:
        """Get a TOTP secret. TOTP starts only after a code is verified."""
        with AllureReport.step(Step.SET_UP_TOTP):
            return self.api.post(ApiPath.TOTP_SETUP, token=token)

    def verify_totp(self, token: str, code: str) -> Response:
        """Turn TOTP on by sending a first code."""
        with AllureReport.step(Step.VERIFY_TOTP):
            return self.api.post(
                ApiPath.TOTP_VERIFY, {"access_token": token, "totp": code}, token=token
            )
