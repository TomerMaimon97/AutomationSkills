"""UI tests of the Toolshop page of one product."""

import pytest

from resources.messages import Check
from resources.names import ApiPath, Defect, StorageKey, UrlPattern
from resources.test_data.toolshop.category_page import HAND_TOOLS
from resources.test_data.toolshop.checkout_page import TOO_MANY
from resources.test_data.toolshop.product_page import (
    ADDED_TO_CART,
    FAVORITE_REFUSED,
    MOCKED_ECO_FRIENDLY,
    MOCKED_ID,
    MOCKED_ORDINARY,
    MOCKED_OUT_OF_STOCK,
    MOCKED_SPECIFIED,
    OTHER_QUANTITY,
    OUT_OF_STOCK,
    QUANTITY_CASES,
)
from resources.types.toolshop.home_page import MockedProduct
from resources.types.toolshop.product_page import TypedQuantity
from resources.types.toolshop.products_page import ProductKind
from src.backend.types.toolshop.products_page import (
    CatalogProduct,
    DetailedProduct,
    RelatedProduct,
)
from src.components.product_page.specification_row import SpecificationRow
from src.pages.toolshop_pages import ToolshopPages
from src.shared.types.environment import Environment
from tests.fixtures.cart_builder import CartBuilder
from tests.fixtures.product_catalog import ProductCatalog
from tests.fixtures.shown_list import ShownList
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def product(cart_builder: CartBuilder) -> CatalogProduct:
    """Return a product that is in stock and no rental."""
    (product,) = cart_builder.products(ProductKind.ORDINARY)
    return product


def open_mocked(network: BrowserNetwork, toolshop: ToolshopPages, mocked: MockedProduct) -> None:
    """Open the page of a made-up product without related products, and wait for its name."""
    network.mock_json(UrlPattern.PRODUCT.format(product_id=MOCKED_ID), mocked.as_json())
    network.mock_json(UrlPattern.RELATED_PRODUCTS.format(product_id=MOCKED_ID), [])
    toolshop.product.open_product(MOCKED_ID)
    Verify.element(toolshop.product.name, Check.PRODUCT_NAME).contains_text(mocked.name)


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0223")
def test_product_page_shows_what_the_api_returns(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
    shown_list: ShownList,
) -> None:
    listing = shown_list.after(
        lambda: toolshop.category.open_category(HAND_TOOLS), toolshop.category.product_names
    )
    # The name of an eco-friendly product holds its badge too.
    chosen = next(product for product in listing.data if not product.is_eco_friendly)

    with network.expect_response(UrlPattern.PRODUCT.format(product_id=chosen.id)) as answer:
        toolshop.category.choose_product(chosen.id)

    product = Verify.response(answer.value).has_status(200).fits(DetailedProduct)
    Verify.value(product.name, Check.PRODUCT_NAME).equals(chosen.name)
    Verify.page(toolshop.product.page).is_at(toolshop.product.path.format(product_id=chosen.id))
    for element, expected, description in (
        (toolshop.product.name, product.name, Check.PRODUCT_NAME),
        (toolshop.product.description, product.description, Check.DESCRIPTION),
        (toolshop.product.category, product.category.name, Check.PRODUCT_CATEGORY),
        (toolshop.product.brand, product.brand.name, Check.PRODUCT_BRAND),
        (toolshop.product.price, f"{product.price:.2f}", Check.PRODUCT_PRICE),
        (toolshop.product.co2_rating, product.co2_rating, Check.CO2_RATING),
    ):
        Verify.element(element, description).has_texts([expected])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("product_specs", "current_frontend")
@pytest.mark.testcase("TC-0224")
def test_specifications_show_every_value_with_its_unit(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    open_mocked(network, toolshop, MOCKED_SPECIFIED)

    expected = MOCKED_SPECIFIED.specifications
    rows = toolshop.product.specifications
    Verify.element(rows, Check.SPECIFICATIONS).has_count(len(expected))
    for index, specification in enumerate(expected):
        row = SpecificationRow(rows.nth(index))
        Verify.element(row.name, Check.SPECIFICATION_NAME).has_texts([specification.name])
        Verify.element(row.value, Check.SPECIFICATION_VALUE).has_texts([specification.value])
        Verify.element(row.unit, Check.SPECIFICATION_UNIT).has_texts(
            [specification.unit] if specification.unit else []
        )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0225")
@pytest.mark.parametrize(
    "mocked", [MOCKED_ECO_FRIENDLY, MOCKED_ORDINARY], ids=["eco-friendly", "ordinary"]
)
def test_only_eco_friendly_products_have_the_eco_badge(
    network: BrowserNetwork, toolshop: ToolshopPages, mocked: MockedProduct
) -> None:
    open_mocked(network, toolshop, mocked)

    Verify.element(toolshop.product.eco_badge, Check.ECO_BADGE).has_count(
        1 if mocked.is_eco_friendly else 0
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0226")
def test_out_of_stock_product_cannot_be_added(
    network: BrowserNetwork, toolshop: ToolshopPages
) -> None:
    open_mocked(network, toolshop, MOCKED_OUT_OF_STOCK)

    Verify.element(toolshop.product.out_of_stock, Check.OUT_OF_STOCK).has_texts([OUT_OF_STOCK])
    for element, description in (
        (toolshop.product.quantity, Check.PRODUCT_QUANTITY),
        (toolshop.product.less, Check.LESS_BUTTON),
        (toolshop.product.more, Check.MORE_BUTTON),
        (toolshop.product.add_to_cart, Check.ADD_BUTTON),
    ):
        Verify.element(element, description).is_disabled()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0227")
@pytest.mark.parametrize(
    "case", QUANTITY_CASES, ids=[case.entered or "empty" for case in QUANTITY_CASES]
)
def test_typed_quantity_is_kept_between_1_and_99(
    toolshop: ToolshopPages, product: CatalogProduct, case: TypedQuantity
) -> None:
    toolshop.product.open_product(product.id)
    quantity = Verify.element(toolshop.product.quantity, Check.PRODUCT_QUANTITY)
    quantity.has_value("1")
    # Most cases end at 1 too, so start from another quantity.
    toolshop.product.quantity.fill(str(OTHER_QUANTITY))
    quantity.has_value(str(OTHER_QUANTITY))

    toolshop.product.quantity.fill(case.entered)

    quantity.has_value(str(case.kept))
    Verify.element(toolshop.product.messages, Check.MESSAGE).has_texts(
        [case.message] if case.message else []
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0228")
def test_quantity_buttons_stop_at_1_and_99(
    toolshop: ToolshopPages, product: CatalogProduct
) -> None:
    toolshop.product.open_product(product.id)
    quantity = Verify.element(toolshop.product.quantity, Check.PRODUCT_QUANTITY)
    message = Verify.element(toolshop.product.messages, Check.MESSAGE)
    # Down from 2 first, or a button that does nothing would pass.
    toolshop.product.more.click()
    quantity.has_value("2")
    toolshop.product.less.click()
    quantity.has_value("1")

    toolshop.product.less.click()

    quantity.has_value("1")

    toolshop.product.quantity.fill("98")
    toolshop.product.more.click()

    quantity.has_value("99")
    message.has_count(0)

    toolshop.product.more.click()

    message.has_texts([TOO_MANY])
    quantity.has_value("99")


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "current_frontend")
@pytest.mark.testcase("TC-0229")
def test_adding_puts_the_chosen_quantity_in_the_cart(
    toolshop: ToolshopPages, product: CatalogProduct, cart_builder: CartBuilder
) -> None:
    toolshop.product.open_product(product.id)

    toolshop.product.buy(3)

    Verify.element(toolshop.product.messages, Check.CONFIRMATION).has_texts([ADDED_TO_CART])
    Verify.element(toolshop.product.header.cart_badge, Check.CART_BADGE).has_texts(["3"])
    cart_id = toolshop.product.page.stored_for_tab(StorageKey.CART) or ""
    Verify.value(cart_builder.read(cart_id).quantities, Check.CART_LINES).equals([(product.id, 3)])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "current_frontend")
@pytest.mark.testcase("TC-0230")
def test_header_count_matches_the_cart_after_a_double_click(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
    product: CatalogProduct,
    cart_builder: CartBuilder,
    environment: Environment,
) -> None:
    sent = network.record_changes(environment.api_url or "")
    toolshop.product.open_product(product.id)

    with network.hold_until_second(UrlPattern.CARTS):
        toolshop.product.add_to_cart.double_click()

    # A shop may rightly ignore the second click. Each one that it does not ignore is confirmed
    # after its answer has changed the header, so then the count is final.
    Verify.element(toolshop.product.messages.first, Check.CONFIRMATION).is_visible()
    carts = sent.count(f"POST {ApiPath.CARTS}")
    additions = sum(change.startswith(f"POST {ApiPath.CARTS}/") for change in sent)
    Verify.element(toolshop.product.messages, Check.CONFIRMATION).has_texts(
        [ADDED_TO_CART] * max(carts, additions)
    )
    shown = int(toolshop.product.header.cart_badge.text)
    cart_id = toolshop.product.page.stored_for_tab(StorageKey.CART) or ""
    lines = cart_builder.read(cart_id).quantities
    Verify.items(lines).all_match(lambda line: line[0] == product.id, Check.CART_LINES)
    with KnownDefect(Defect.PRODUCT_DOUBLE_CLICK):
        Verify.value(shown, Check.HEADER_COUNT).equals(sum(quantity for _, quantity in lines))


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0231")
def test_signed_out_visitor_cannot_add_a_favourite(
    network: BrowserNetwork,
    toolshop: ToolshopPages,
    product: CatalogProduct,
    environment: Environment,
) -> None:
    toolshop.product.open_product(product.id)

    with network.expect_response(UrlPattern.FAVORITES.format(api=environment.api_url)) as answer:
        toolshop.product.mark_as_favorite()

    Verify.response(answer.value).has_status(401)
    Verify.element(toolshop.product.messages, Check.ERROR).has_texts([FAVORITE_REFUSED])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0233")
def test_related_product_opens_its_own_page(
    network: BrowserNetwork, toolshop: ToolshopPages, product_catalog: ProductCatalog
) -> None:
    product, others = product_catalog.with_others(product_catalog.read_all())
    # Another price, or a page that keeps the old one would pass. An eco-friendly product
    # shows its badge in its name.
    chosen = next(
        other for other in others if other.price != product.price and not other.is_eco_friendly
    )
    related_to = UrlPattern.RELATED_PRODUCTS
    with network.expect_response(related_to.format(product_id=product.id)) as first_answer:
        toolshop.product.open_product(product.id)
    first = Verify.response(first_answer.value).has_status(200).fits_each(RelatedProduct)
    names = Verify.element(toolshop.product.related_names, Check.RELATED_NAMES)
    names.has_texts([item.name for item in first])

    with network.expect_response(related_to.format(product_id=chosen.id)) as second_answer:
        toolshop.product.choose_related(chosen.name)

    Verify.page(toolshop.product.page).is_at(toolshop.product.path.format(product_id=chosen.id))
    Verify.element(toolshop.product.name, Check.PRODUCT_NAME).has_texts([chosen.name])
    Verify.element(toolshop.product.price, Check.PRODUCT_PRICE).has_texts([f"{chosen.price:.2f}"])
    second = Verify.response(second_answer.value).has_status(200).fits_each(RelatedProduct)
    Verify.items([item.name for item in second]).includes(product.name).excludes(chosen.name)
    names.has_texts([item.name for item in second])
