"""The one way for tests to reach SauceDemo."""

from functools import cached_property

from src.pages.saucedemo.saucedemo_manager import SauceDemoPagesManager
from tests.fixtures.site_manager import SiteManager


class SauceDemoManager(SiteManager):
    """Offers everything of SauceDemo.

    Example:
        sauce.ui.login.open()
    """

    @cached_property
    def ui(self) -> SauceDemoPagesManager:
        """The pages in the test's browser tab, not opened yet."""
        return SauceDemoPagesManager(self._tab)
