"""UI tests of the Toolshop rentals page, and of the page of one rental."""

import pytest

from resources.messages import Check
from resources.names import Key, StorageKey, UrlPattern
from resources.test_data.toolshop.product_page import ADDED_TO_CART
from resources.test_data.toolshop.rentals_page import HOURS, MOST_HOURS, PER_HOUR
from resources.types.toolshop.products_page import ProductKind
from src.backend.types.toolshop.products_page import CatalogProduct, RentalList
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.verifications.verify import Verify


@pytest.fixture
def rental(toolshop: ToolshopManager) -> CatalogProduct:
    """Return a product for rent."""
    (rental,) = toolshop.carts.products(ProductKind.RENTAL)
    return rental


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0236")
def test_rentals_page_lists_every_rental(toolshop: ToolshopManager) -> None:
    """The rentals page shows the name, description and picture of every rental.

    Flow: read the API's answer while the page opens, then compare all three.
    """
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.rentals.open()

    listed = Verify.response(answer.value).has_status(200).fits(RentalList)
    Verify.value(listed.data, Check.PRODUCTS).differs_from([])
    not_rented = [product.name for product in listed.data if not product.is_rental]
    Verify.value(not_rented, Check.IS_RENTAL).equals([])
    # The page has no page buttons, so one answer must hold them all.
    Verify.value(len(listed.data), Check.PRODUCT_COUNT).equals(listed.total)

    Verify.element(toolshop.ui.rentals.names, Check.PRODUCT_NAMES).has_texts(
        [product.name for product in listed.data]
    )
    Verify.element(toolshop.ui.rentals.descriptions, Check.DESCRIPTIONS).has_texts(
        [product.description for product in listed.data]
    )

    # Only the file names, because the folder is not part of the API's answer.
    files = [source.rpartition("/")[2] for source in toolshop.ui.rentals.pictures.attributes("src")]
    Verify.value(files, Check.PICTURES).equals(
        [product.product_image.file_name for product in listed.data]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0237")
def test_rental_total_follows_the_chosen_hours(
    toolshop: ToolshopManager, rental: CatalogProduct
) -> None:
    """The total of a rental is its hourly price times the chosen hours.

    Flow: choose a rental, check the price of one hour, choose more hours, check the total.
    """
    toolshop.ui.rentals.open()

    toolshop.ui.rentals.choose_rental(rental.id)

    Verify.page(toolshop.ui.product.page).is_at(
        toolshop.ui.product.path.format(product_id=rental.id)
    )
    Verify.element(toolshop.ui.product.name, Check.PRODUCT_NAME).has_texts([rental.name])
    Verify.element(toolshop.ui.product.price, Check.HOURLY_PRICE).has_texts([f"{rental.price:.2f}"])
    Verify.element(toolshop.ui.product.price_line, Check.HOURLY_PRICE).contains_text(PER_HOUR)
    Verify.element(toolshop.ui.product.duration, Check.DURATION).has_texts(["1"])
    total = Verify.element(toolshop.ui.product.total_price, Check.RENTAL_TOTAL)
    total.has_texts([f"{rental.price:.2f}"])

    toolshop.ui.product.change_duration(Key.RIGHT, HOURS - 1)

    Verify.element(toolshop.ui.product.duration, Check.DURATION).has_texts([str(HOURS)])
    total.has_texts([f"{rental.price * HOURS:.2f}"])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0238")
def test_rental_duration_stays_between_1_and_10_hours(
    toolshop: ToolshopManager, rental: CatalogProduct
) -> None:
    """The duration of a rental cannot go below 1 or above 10 hours.

    Flow: try to go below 1, move up to 10, then try to go further.
    """
    toolshop.ui.product.open_product(rental.id)
    duration = Verify.element(toolshop.ui.product.duration, Check.DURATION)
    duration.has_texts(["1"])

    toolshop.ui.product.change_duration(Key.LEFT)

    duration.has_texts(["1"])

    # Up to 2 first, or a slider that does nothing would pass.
    toolshop.ui.product.change_duration(Key.RIGHT)

    duration.has_texts(["2"])

    toolshop.ui.product.change_duration(Key.RIGHT, MOST_HOURS - 2)
    duration.has_texts([str(MOST_HOURS)])
    toolshop.ui.product.change_duration(Key.RIGHT)

    duration.has_texts([str(MOST_HOURS)])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "current_frontend")
@pytest.mark.testcase("TC-0239")
def test_adding_a_rental_puts_its_hours_in_the_cart(
    toolshop: ToolshopManager, rental: CatalogProduct
) -> None:
    """A rental is put in the cart with the chosen hours as its quantity.

    Flow: choose the hours, add the rental, check the header, then read the stored cart in the API.
    """
    toolshop.ui.product.open_product(rental.id)
    toolshop.ui.product.change_duration(Key.RIGHT, HOURS - 1)
    Verify.element(toolshop.ui.product.duration, Check.DURATION).has_texts([str(HOURS)])

    toolshop.ui.product.add_to_cart.click()

    Verify.element(toolshop.ui.product.messages, Check.CONFIRMATION).has_texts([ADDED_TO_CART])
    Verify.element(toolshop.ui.product.header.cart_badge, Check.CART_BADGE).has_texts([str(HOURS)])
    cart_id = toolshop.ui.product.page.stored_for_tab(StorageKey.CART) or ""
    Verify.value(toolshop.carts.read(cart_id).quantities, Check.CART_LINES).equals(
        [(rental.id, HOURS)]
    )
