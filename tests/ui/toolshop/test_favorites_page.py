"""UI tests of the Toolshop favourites page."""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.toolshop.account_page import (
    FAVORITE_ADDED,
    FAVORITE_REPEATED,
    NO_FAVORITES,
)
from resources.types.toolshop.products_page import ProductKind
from src.backend.types.toolshop.favorites_page import Favorite
from src.backend.types.toolshop.users_page import AccessToken
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.mark.requires_feature("current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0170")
def test_favourite_can_be_added_and_removed(toolshop: ToolshopManager) -> None:
    """A customer can add a favourite and remove it again.

    Flow: mark a product, find it in the list, remove it, reload and check that the list is empty.
    """
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    toolshop.ui.product.open_product(product.id)

    toolshop.ui.product.mark_as_favorite()

    Verify.element(toolshop.ui.product.messages, Check.MESSAGE).has_texts([FAVORITE_ADDED])

    toolshop.ui.favorites.open()
    names, empty = toolshop.ui.favorites.product_names, toolshop.ui.favorites.empty_message
    Verify.element(names, Check.FAVORITES).has_texts([product.name])

    # Removed from the page at once.
    toolshop.ui.favorites.remove_only_favorite()

    Verify.element(empty, Check.NO_FAVORITES).contains_text(NO_FAVORITES)
    Verify.element(names, Check.FAVORITES).has_count(0)

    # The page also says so while its list loads, so the list itself must be seen to be empty.
    with toolshop.network.expect_response(
        UrlPattern.FAVORITES.format(api=toolshop.environment.api_url)
    ) as listed:
        toolshop.ui.page.reload()
    favorites = Verify.response(listed.value).has_status(200).fits_each(Favorite)
    Verify.value(favorites, Check.FAVORITES).equals([])
    Verify.element(empty, Check.NO_FAVORITES).contains_text(NO_FAVORITES)
    Verify.element(names, Check.FAVORITES).has_count(0)


@pytest.mark.requires_feature("current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0171")
def test_same_favourite_is_not_added_twice(
    toolshop: ToolshopManager, session: AccessToken, favorite: Favorite
) -> None:
    """Marking a favourite again is refused, and the list keeps it only once."""
    toolshop.ui.product.open_product(favorite.product_id)

    toolshop.ui.product.mark_as_favorite()

    Verify.element(toolshop.ui.product.messages, Check.MESSAGE).has_texts([FAVORITE_REPEATED])
    listed = Verify.response(toolshop.api.favorites.list_own(session.access_token)).has_status(200)
    Verify.value(listed.fits_each(Favorite), Check.FAVORITES).equals([favorite])
