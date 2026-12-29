"""The one way for tests to reach SauceDemo."""

from functools import cached_property

from src.pages.saucedemo_pages import SauceDemoPages
from tests.fixtures.site_manager import SiteManager


class SauceDemoManager(SiteManager):
    """Offers everything of SauceDemo.

    Example:
        sauce.ui.login.open()
    """

    @cached_property
    def ui(self) -> SauceDemoPages:
        """The pages in the test's browser tab, not opened yet."""
        return SauceDemoPages(self._tab)
