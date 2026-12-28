"""UI tests of the Toolshop rentals page, and of the page of one rental."""

import pytest

from resources.messages import Check
from resources.names import Key, StorageKey, UrlPattern
from resources.test_data.toolshop.product_page import ADDED_TO_CART
from resources.test_data.toolshop.rentals_page import HOURS, MOST_HOURS, PER_HOUR
from resources.types.toolshop.products_page import ProductKind
from src.backend.types.toolshop.products_page import CatalogProduct, RentalList
from src.pages.toolshop_pages import ToolshopPages
from tests.fixtures.cart_builder import CartBuilder
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.fixture
def rental(cart_builder: CartBuilder) -> CatalogProduct:
    """Return a product for rent."""
    (rental,) = cart_builder.products(ProductKind.RENTAL)
    return rental


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0236")
def test_rentals_page_lists_every_rental(network: BrowserNetwork, toolshop: ToolshopPages) -> None:
    with network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.rentals.open()

    listed = Verify.response(answer.value).has_status(200).fits(RentalList)
    Verify.items(listed.data).all_match(lambda product: product.is_rental, Check.IS_RENTAL)
    # The page has no page buttons, so one answer must hold them all.
    Verify.value(len(listed.data), Check.PRODUCT_COUNT).equals(listed.total)
    Verify.element(toolshop.rentals.names, Check.PRODUCT_NAMES).has_texts(
        [product.name for product in listed.data]
    )
    Verify.element(toolshop.rentals.descriptions, Check.DESCRIPTIONS).has_texts(
        [product.description for product in listed.data]
    )
    files = [source.rpartition("/")[2] for source in toolshop.rentals.pictures.attributes("src")]
    Verify.value(files, Check.PICTURES).equals(
        [product.product_image.file_name for product in listed.data]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0237")
def test_rental_total_follows_the_chosen_hours(
    toolshop: ToolshopPages, rental: CatalogProduct
) -> None:
    toolshop.rentals.open()

    toolshop.rentals.choose_rental(rental.id)

    Verify.page(toolshop.product.page).is_at(toolshop.product.path.format(product_id=rental.id))
    Verify.element(toolshop.product.name, Check.PRODUCT_NAME).has_texts([rental.name])
    Verify.element(toolshop.product.price, Check.HOURLY_PRICE).has_texts([f"{rental.price:.2f}"])
    Verify.element(toolshop.product.price_line, Check.HOURLY_PRICE).contains_text(PER_HOUR)
    Verify.element(toolshop.product.duration, Check.DURATION).has_texts(["1"])
    total = Verify.element(toolshop.product.total_price, Check.RENTAL_TOTAL)
    total.has_texts([f"{rental.price:.2f}"])

    toolshop.product.change_duration(Key.RIGHT, HOURS - 1)

    Verify.element(toolshop.product.duration, Check.DURATION).has_texts([str(HOURS)])
    total.has_texts([f"{rental.price * HOURS:.2f}"])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0238")
def test_rental_duration_stays_between_1_and_10_hours(
    toolshop: ToolshopPages, rental: CatalogProduct
) -> None:
    toolshop.product.open_product(rental.id)
    duration = Verify.element(toolshop.product.duration, Check.DURATION)
    duration.has_texts(["1"])

    toolshop.product.change_duration(Key.LEFT)

    duration.has_texts(["1"])

    toolshop.product.change_duration(Key.RIGHT)

    duration.has_texts(["2"])

    toolshop.product.change_duration(Key.RIGHT, MOST_HOURS - 2)
    duration.has_texts([str(MOST_HOURS)])
    toolshop.product.change_duration(Key.RIGHT)

    duration.has_texts([str(MOST_HOURS)])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "current_frontend")
@pytest.mark.testcase("TC-0239")
def test_adding_a_rental_puts_its_hours_in_the_cart(
    toolshop: ToolshopPages, rental: CatalogProduct, cart_builder: CartBuilder
) -> None:
    toolshop.product.open_product(rental.id)
    toolshop.product.change_duration(Key.RIGHT, HOURS - 1)
    Verify.element(toolshop.product.duration, Check.DURATION).has_texts([str(HOURS)])

    toolshop.product.add_to_cart.click()

    Verify.element(toolshop.product.messages, Check.CONFIRMATION).has_texts([ADDED_TO_CART])
    Verify.element(toolshop.product.header.cart_badge, Check.CART_BADGE).has_texts([str(HOURS)])
    cart_id = toolshop.product.page.stored_for_tab(StorageKey.CART) or ""
    Verify.value(cart_builder.read(cart_id).quantities, Check.CART_LINES).equals(
        [(rental.id, HOURS)]
    )
