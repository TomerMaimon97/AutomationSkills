"""The sign-in page of the Test Runner API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ServerPath
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class SignInPage:
    """Signs in. This way works only on the computer that runs the site."""

    api: ApiClient

    def sign_in(self) -> Response:
        """Get a token of the owner."""
        with AllureReport.step(Step.SIGN_IN_HERE):
            return self.api.post(ServerPath.LOCAL_SIGN_IN)
