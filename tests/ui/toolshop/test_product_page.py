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
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.fixture
def product(toolshop: ToolshopManager) -> CatalogProduct:
    """Return a product that is in stock and no rental."""
    (product,) = toolshop.carts.products(ProductKind.ORDINARY)
    return product


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0223")
def test_product_page_shows_what_the_api_returns(toolshop: ToolshopManager) -> None:
    """The product page shows the same details as the API.

    Flow: choose a product in a category, read the API's answer, compare every detail on the page.
    """
    with toolshop.network.expect_response(UrlPattern.PRODUCT_LIST) as answer:
        toolshop.ui.category.open_category(HAND_TOOLS)
    listing = toolshop.shown_list.read(answer.value, toolshop.ui.category.product_names)
    # The name of an eco-friendly product holds its badge too.
    chosen = next(product for product in listing.data if not product.is_eco_friendly)

    with toolshop.network.expect_response(
        UrlPattern.PRODUCT.format(product_id=chosen.id)
    ) as answer:
        toolshop.ui.category.choose_product(chosen.id)

    product = Verify.response(answer.value).has_status(200).fits(DetailedProduct)
    Verify.value(product.name, Check.PRODUCT_NAME).equals(chosen.name)
    Verify.page(toolshop.ui.product.page).is_at(
        toolshop.ui.product.path.format(product_id=chosen.id)
    )

    Verify.element(toolshop.ui.product.name, Check.PRODUCT_NAME).has_texts([product.name])
    Verify.element(toolshop.ui.product.description, Check.DESCRIPTION).has_texts(
        [product.description]
    )
    Verify.element(toolshop.ui.product.category, Check.PRODUCT_CATEGORY).has_texts(
        [product.category.name]
    )
    Verify.element(toolshop.ui.product.brand, Check.PRODUCT_BRAND).has_texts([product.brand.name])
    Verify.element(toolshop.ui.product.price, Check.PRODUCT_PRICE).has_texts(
        [f"{product.price:.2f}"]
    )
    Verify.element(toolshop.ui.product.co2_rating, Check.CO2_RATING).has_texts([product.co2_rating])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("product_specs", "current_frontend")
@pytest.mark.testcase("TC-0224")
def test_specifications_show_every_value_with_its_unit(toolshop: ToolshopManager) -> None:
    """Each specification shows its name and value, and a unit only if it has one.

    Flow: open a made-up product with specifications, then check them row by row.
    """
    toolshop.network.mock_json(
        UrlPattern.PRODUCT.format(product_id=MOCKED_ID), MOCKED_SPECIFIED.as_json()
    )
    toolshop.network.mock_json(UrlPattern.RELATED_PRODUCTS.format(product_id=MOCKED_ID), [])
    toolshop.ui.product.open_product(MOCKED_ID)
    Verify.element(toolshop.ui.product.name, Check.PRODUCT_NAME).contains_text(
        MOCKED_SPECIFIED.name
    )

    expected = MOCKED_SPECIFIED.specifications
    rows = toolshop.ui.product.specifications
    Verify.element(rows, Check.SPECIFICATIONS).has_count(len(expected))
    for index, specification in enumerate(expected):
        row = SpecificationRow(rows.nth(index))
        Verify.element(row.name, Check.SPECIFICATION_NAME).has_texts([specification.name])
        Verify.element(row.value, Check.SPECIFICATION_VALUE).has_texts([specification.value])
        Verify.element(row.unit, Check.SPECIFICATION_UNIT).has_texts(specification.units)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0225")
@pytest.mark.parametrize(
    ("mocked", "badges"),
    [(MOCKED_ECO_FRIENDLY, 1), (MOCKED_ORDINARY, 0)],
    ids=["eco-friendly", "ordinary"],
)
def test_only_eco_friendly_products_have_the_eco_badge(
    toolshop: ToolshopManager, mocked: MockedProduct, badges: int
) -> None:
    """Eco-friendly products have the badge, and other products do not."""
    toolshop.network.mock_json(UrlPattern.PRODUCT.format(product_id=MOCKED_ID), mocked.as_json())
    toolshop.network.mock_json(UrlPattern.RELATED_PRODUCTS.format(product_id=MOCKED_ID), [])
    toolshop.ui.product.open_product(MOCKED_ID)
    Verify.element(toolshop.ui.product.name, Check.PRODUCT_NAME).contains_text(mocked.name)

    Verify.element(toolshop.ui.product.eco_badge, Check.ECO_BADGE).has_count(badges)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0226")
def test_out_of_stock_product_cannot_be_added(toolshop: ToolshopManager) -> None:
    """A product that is out of stock says so, and every control for buying it is disabled.

    Flow: open a made-up product that is out of stock, then check the message and each control.
    """
    toolshop.network.mock_json(
        UrlPattern.PRODUCT.format(product_id=MOCKED_ID), MOCKED_OUT_OF_STOCK.as_json()
    )
    toolshop.network.mock_json(UrlPattern.RELATED_PRODUCTS.format(product_id=MOCKED_ID), [])
    toolshop.ui.product.open_product(MOCKED_ID)
    Verify.element(toolshop.ui.product.name, Check.PRODUCT_NAME).contains_text(
        MOCKED_OUT_OF_STOCK.name
    )

    Verify.element(toolshop.ui.product.out_of_stock, Check.OUT_OF_STOCK).has_texts([OUT_OF_STOCK])
    Verify.element(toolshop.ui.product.quantity, Check.PRODUCT_QUANTITY).is_disabled()
    Verify.element(toolshop.ui.product.less, Check.LESS_BUTTON).is_disabled()
    Verify.element(toolshop.ui.product.more, Check.MORE_BUTTON).is_disabled()
    Verify.element(toolshop.ui.product.add_to_cart, Check.ADD_BUTTON).is_disabled()


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0227")
@pytest.mark.parametrize(
    "case", QUANTITY_CASES, ids=[case.entered or "empty" for case in QUANTITY_CASES]
)
def test_typed_quantity_is_kept_between_1_and_99(
    toolshop: ToolshopManager, product: CatalogProduct, case: TypedQuantity
) -> None:
    """A typed quantity is corrected to the range of 1 to 99, with a message where needed."""
    toolshop.ui.product.open_product(product.id)
    quantity = Verify.element(toolshop.ui.product.quantity, Check.PRODUCT_QUANTITY)
    quantity.has_value("1")
    # Most cases end at 1 too, so start from another quantity.
    toolshop.ui.product.quantity.fill(str(OTHER_QUANTITY))
    quantity.has_value(str(OTHER_QUANTITY))

    toolshop.ui.product.quantity.fill(case.entered)

    quantity.has_value(str(case.kept))
    Verify.element(toolshop.ui.product.messages, Check.MESSAGE).has_texts(case.messages)


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0228")
def test_quantity_buttons_stop_at_1_and_99(
    toolshop: ToolshopManager, product: CatalogProduct
) -> None:
    """The quantity buttons stop at 1 and at 99, and going above 99 shows a message.

    Flow: go up and down around 1, then from 98 to 99 and one step further.
    """
    toolshop.ui.product.open_product(product.id)
    quantity = Verify.element(toolshop.ui.product.quantity, Check.PRODUCT_QUANTITY)
    message = Verify.element(toolshop.ui.product.messages, Check.MESSAGE)
    # Down from 2 first, or a button that does nothing would pass.
    toolshop.ui.product.more.click()
    quantity.has_value("2")
    toolshop.ui.product.less.click()
    quantity.has_value("1")

    toolshop.ui.product.less.click()

    quantity.has_value("1")

    # The upper end: 99 is still allowed, and only the step after it is refused.
    toolshop.ui.product.quantity.fill("98")
    toolshop.ui.product.more.click()

    quantity.has_value("99")
    message.has_count(0)

    toolshop.ui.product.more.click()

    message.has_texts([TOO_MANY])
    quantity.has_value("99")


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "current_frontend")
@pytest.mark.testcase("TC-0229")
def test_adding_puts_the_chosen_quantity_in_the_cart(
    toolshop: ToolshopManager, product: CatalogProduct
) -> None:
    """Adding a product puts the chosen quantity in the cart.

    Flow: buy three, check the message and the header, then read the stored cart in the API.
    """
    toolshop.ui.product.open_product(product.id)

    toolshop.ui.product.buy(3)

    Verify.element(toolshop.ui.product.messages, Check.CONFIRMATION).has_texts([ADDED_TO_CART])
    Verify.element(toolshop.ui.product.header.cart_badge, Check.CART_BADGE).has_texts(["3"])
    cart_id = toolshop.ui.product.page.stored_for_tab(StorageKey.CART) or ""
    Verify.value(toolshop.carts.read(cart_id).quantities, Check.CART_LINES).equals(
        [(product.id, 3)]
    )


@pytest.mark.prod_safe
@pytest.mark.requires_feature("carts", "current_frontend")
@pytest.mark.testcase("TC-0230")
def test_header_count_matches_the_cart_after_a_double_click(
    toolshop: ToolshopManager, product: CatalogProduct
) -> None:
    """After a double click on the add button, the header count equals the stored cart.

    Flow: double click while the first request is held back, wait for every confirmation, compare.
    """
    sent = toolshop.network.record_changes(toolshop.environment.api_url or "")
    toolshop.ui.product.open_product(product.id)

    with toolshop.network.hold_until_second(UrlPattern.CARTS):
        toolshop.ui.product.add_to_cart.double_click()

    # A shop may rightly ignore the second click. Each one that it does not ignore is confirmed
    # after its answer has changed the header, so then the count is final.
    Verify.element(toolshop.ui.product.messages.first, Check.CONFIRMATION).is_visible()
    carts = sent.count(f"POST {ApiPath.CARTS}")
    additions = sum(change.startswith(f"POST {ApiPath.CARTS}/") for change in sent)
    Verify.element(toolshop.ui.product.messages, Check.CONFIRMATION).has_texts(
        [ADDED_TO_CART] * max(carts, additions)
    )

    # Compare the number in the header with what the server stored.
    shown = int(toolshop.ui.product.header.cart_badge.text)
    cart_id = toolshop.ui.product.page.stored_for_tab(StorageKey.CART) or ""
    lines = toolshop.carts.read(cart_id).quantities
    Verify.items([product_id for product_id, _ in lines]).all_equal(product.id, Check.CART_LINES)
    # Known bug: two carts are made, and the products are split between them.
    with KnownDefect(Defect.PRODUCT_DOUBLE_CLICK):
        Verify.value(shown, Check.HEADER_COUNT).equals(sum(quantity for _, quantity in lines))


@pytest.mark.security
@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0231")
def test_signed_out_visitor_cannot_add_a_favourite(
    toolshop: ToolshopManager, product: CatalogProduct
) -> None:
    """A visitor who is not signed in cannot add a favourite, and is told so."""
    toolshop.ui.product.open_product(product.id)

    with toolshop.network.expect_response(
        UrlPattern.FAVORITES.format(api=toolshop.environment.api_url)
    ) as answer:
        toolshop.ui.product.mark_as_favorite()

    Verify.response(answer.value).has_status(401)
    Verify.element(toolshop.ui.product.messages, Check.ERROR).has_texts([FAVORITE_REFUSED])


@pytest.mark.prod_safe
@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0233")
def test_related_product_opens_its_own_page(toolshop: ToolshopManager) -> None:
    """A related product opens its own page, with its own price and related products.

    Flow: open a product, choose a related one, then check that every part of the page changed.
    """
    product, others = toolshop.catalog.with_others(toolshop.catalog.read_all())
    # Another price, or a page that keeps the old one would pass. An eco-friendly product
    # shows its badge in its name.
    chosen = next(
        other for other in others if other.price != product.price and not other.is_eco_friendly
    )
    related_to = UrlPattern.RELATED_PRODUCTS
    with toolshop.network.expect_response(related_to.format(product_id=product.id)) as first_answer:
        toolshop.ui.product.open_product(product.id)
    first = Verify.response(first_answer.value).has_status(200).fits_each(RelatedProduct)
    names = Verify.element(toolshop.ui.product.related_names, Check.RELATED_NAMES)
    names.has_texts([item.name for item in first])

    with toolshop.network.expect_response(related_to.format(product_id=chosen.id)) as second_answer:
        toolshop.ui.product.choose_related(chosen.name)

    Verify.page(toolshop.ui.product.page).is_at(
        toolshop.ui.product.path.format(product_id=chosen.id)
    )
    Verify.element(toolshop.ui.product.name, Check.PRODUCT_NAME).has_texts([chosen.name])
    Verify.element(toolshop.ui.product.price, Check.PRODUCT_PRICE).has_texts(
        [f"{chosen.price:.2f}"]
    )
    # The list is new too: it holds the first product, and not the one that is open now.
    second = Verify.response(second_answer.value).has_status(200).fits_each(RelatedProduct)
    Verify.items([item.name for item in second]).includes(product.name).excludes(chosen.name)
    names.has_texts([item.name for item in second])
