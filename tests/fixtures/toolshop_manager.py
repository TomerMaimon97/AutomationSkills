"""The one way for tests to reach the Toolshop."""

from functools import cached_property
from typing import cast

from resources.names import Fixture
from src.backend.pages.toolshop.toolshop_manager import ToolshopApiManager
from src.pages.toolshop.checkout_page import CheckoutPage
from src.pages.toolshop.toolshop_manager import ToolshopPagesManager
from tests.fixtures.cart_builder import CartBuilder
from tests.fixtures.product_catalog import ProductCatalog
from tests.fixtures.shown_list import ShownList
from tests.fixtures.site_manager import SiteManager


class ToolshopManager(SiteManager):
    """Offers everything of the Toolshop.

    Example:
        toolshop.ui.login.open()
        toolshop.api.cart.read(cart_id)
    """

    @cached_property
    def ui(self) -> ToolshopPagesManager:
        """The pages in the test's browser tab, not opened yet. See ``checkout`` for that page."""
        return ToolshopPagesManager(self._tab)

    @property
    def checkout(self) -> CheckoutPage:
        """The checkout page, not opened yet.

        It always comes from its fixture, whose guard stops real orders on public sites from
        here on. Never construct it here.
        """
        return cast("CheckoutPage", self._request.getfixturevalue(Fixture.CHECKOUT_PAGE))

    @property
    def api(self) -> ToolshopApiManager:
        """The pages of the API."""
        return cast("ToolshopApiManager", self._request.getfixturevalue(Fixture.TOOLSHOP_API))

    @property
    def carts(self) -> CartBuilder:
        """Makes carts with products of a chosen kind."""
        return cast("CartBuilder", self._request.getfixturevalue(Fixture.CART_BUILDER))

    @cached_property
    def catalog(self) -> ProductCatalog:
        """Reads whole product lists, through all of their pages."""
        return ProductCatalog(self.api.products)

    @cached_property
    def shown_list(self) -> ShownList:
        """Compares the product list on the page with the shop's own answer."""
        return ShownList()
