"""The postcode lookup page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class PostcodeLookupPage:
    """The lookup of addresses. Tests decide what to check in the responses."""

    api: ApiClient

    def find(self, country: str, postcode: str, house_number: str) -> Response:
        """Look up the address of a house."""
        with AllureReport.step(Step.LOOK_UP_POSTCODE):
            return self.api.get(
                ApiPath.POSTCODE_LOOKUP,
                {"country": country, "postcode": postcode, "house_number": house_number},
            )
