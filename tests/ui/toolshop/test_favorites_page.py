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
from src.backend.pages.toolshop.favorites_page import FavoritesPage as FavoritesApiPage
from src.backend.types.toolshop.favorites_page import Favorite
from src.backend.types.toolshop.users_page import AccessToken
from src.pages.toolshop.favorites_page import FavoritesPage
from src.pages.toolshop.product_page import ProductPage
from src.shared.types.environment import Environment
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.requires_feature("users", "favorites", "products", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0170")
@pytest.mark.requirement("ACCOUNT-09")
def test_favourite_can_be_added_and_removed(
    cart_builder: CartBuilder,
    product_page: ProductPage,
    favorites_ui_page: FavoritesPage,
    network: BrowserNetwork,
    environment: Environment,
) -> None:
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    product_page.open_product(product.id)

    product_page.mark_as_favorite()

    Verify.element(product_page.messages, Check.MESSAGE).has_texts([FAVORITE_ADDED])
    favorites_ui_page.open()
    names, empty = favorites_ui_page.product_names, favorites_ui_page.empty_message
    Verify.element(names, Check.FAVORITES).has_texts([product.name])

    favorites_ui_page.remove_only_favorite()

    Verify.element(empty, Check.NO_FAVORITES).contains_text(NO_FAVORITES)
    Verify.element(names, Check.FAVORITES).has_count(0)
    # The page also says so while its list loads, so the list itself must be seen to be empty.
    with network.expect_response(UrlPattern.FAVORITES.format(api=environment.api_url)) as listed:
        favorites_ui_page.page.reload()
    favorites = Verify.response(listed.value).has_status(200).fits_each(Favorite)
    Verify.value(favorites, Check.FAVORITES).equals([])
    Verify.element(empty, Check.NO_FAVORITES).contains_text(NO_FAVORITES)
    Verify.element(names, Check.FAVORITES).has_count(0)


@pytest.mark.requires_feature("users", "favorites", "products", "current_frontend")
@pytest.mark.usefixtures("signed_in")
@pytest.mark.testcase("TC-0171")
@pytest.mark.requirement("ACCOUNT-10")
def test_same_favourite_is_not_added_twice(
    favorites_page: FavoritesApiPage,
    product_page: ProductPage,
    session: AccessToken,
    favorite: Favorite,
) -> None:
    product_page.open_product(favorite.product_id)

    product_page.mark_as_favorite()

    Verify.element(product_page.messages, Check.MESSAGE).has_texts([FAVORITE_REPEATED])
    listed = Verify.response(favorites_page.list_own(session.access_token)).has_status(200)
    Verify.value(listed.fits_each(Favorite), Check.FAVORITES).equals([favorite])
