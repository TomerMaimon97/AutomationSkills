"""What the managers of all sites offer to tests."""

from typing import cast

import pytest

from resources.names import Fixture
from src.shared.types.environment import Environment
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


class SiteManager:
    """The one way for a test to reach a site. Each part is set up when it is first used.

    So a test that only calls the API never opens a browser.
    """

    def __init__(self, request: pytest.FixtureRequest) -> None:
        self._request = request

    @property
    def environment(self) -> Environment:
        """The environment under test."""
        return cast("Environment", self._request.getfixturevalue(Fixture.ENVIRONMENT))

    @property
    def network(self) -> BrowserNetwork:
        """The network traffic of the test's browser tab."""
        return cast("BrowserNetwork", self._request.getfixturevalue(Fixture.NETWORK))

    @property
    def _tab(self) -> BrowserPage:
        return cast("BrowserPage", self._request.getfixturevalue(Fixture.BROWSER_PAGE))
