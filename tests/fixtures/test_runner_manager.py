"""The one way for tests to reach the running Test Runner."""

from functools import cached_property
from typing import ClassVar, cast

from resources.names import Fixture
from src.backend.pages.test_runner.test_runner_manager import TestRunnerApiManager
from src.pages.test_runner.test_runner_manager import TestRunnerPagesManager
from tests.fixtures.site_manager import SiteManager


class TestRunnerManager(SiteManager):
    """Offers everything of Test Runner.

    Example:
        runner.ui.case.open_record(stored_case.id)
    """

    # Its name would otherwise make pytest look for tests in it.
    __test__: ClassVar[bool] = False

    @cached_property
    def ui(self) -> TestRunnerPagesManager:
        """The pages in the test's browser tab, not opened yet."""
        return TestRunnerPagesManager(self._tab)

    @property
    def api(self) -> TestRunnerApiManager:
        """The pages of the API."""
        return cast("TestRunnerApiManager", self._request.getfixturevalue(Fixture.RUNNER_API))
