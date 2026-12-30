"""Reading of the whole product list for the Toolshop tests."""

from collections import Counter

from resources.messages import Check
from resources.types.toolshop.products_page import (
    NO_FILTER,
    FilterCombination,
    FilterKind,
    PriceRange,
    ProductFilter,
    ProductSort,
)
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.types.toolshop.products_page import (
    ListedPage,
    ListedProduct,
    ProductGroup,
    ProductListing,
)
from utilities.verifications.verify import Verify


class ProductCatalog:
    """Reads every page of the product list, and works out what filters must leave of it.

    Example:
        full = toolshop.catalog.read_all()
        filters = toolshop.catalog.choose(FilterKind.BRAND, full)
        expected = toolshop.catalog.expect(filters, full)
    """

    def __init__(self, products_page: ProductsPage) -> None:
        self._products_page = products_page

    def read(
        self,
        filters: ProductFilter = NO_FILTER,
        *,
        sort: ProductSort | None = None,
        main_category: str | None = None,
    ) -> ProductListing:
        """Read all pages of a list, and verify that they hold as many products as they say."""
        products: list[ListedProduct] = []
        page = last_page = 1
        total = 0
        while page <= last_page:
            response = self._products_page.list_page(
                filters, page, sort=sort, main_category=main_category
            )
            listed = Verify.response(response).has_status(200).fits(ListedPage)
            products += listed.data
            last_page, total = listed.last_page, listed.total
            page += 1
        Verify.value(len(products), Check.PRODUCT_COUNT).equals(total).differs_from(0)
        return ProductListing(total=total, products=products)

    def read_all(self) -> ProductListing:
        """Read the full list, sorted by name, because pages without a sorting repeat products."""
        full = self.read(sort=ProductSort.NAME_UP)
        Verify.value(full.repeated, Check.REPEATED_PRODUCTS).equals([])
        return full

    @staticmethod
    def with_others(listing: ProductListing) -> tuple[ListedProduct, list[ListedProduct]]:
        """Return a product of the largest category, and the other products of that category."""
        sizes = Counter(product.category.id for product in listing.products)
        (largest, _), *_ = sizes.most_common(1)
        product, *others = listing.in_categories({largest}).products
        Verify.value(others, Check.PRODUCTS).differs_from([])
        return product, others

    @staticmethod
    def largest_brand(listing: ProductListing) -> ProductGroup:
        """Return the brand with the most products, whose list has several pages."""
        brands = {product.brand.id: product.brand for product in listing.products}
        ((largest, _),) = Counter(product.brand.id for product in listing.products).most_common(1)
        return brands[largest]

    @staticmethod
    def choose(kind: FilterKind, listing: ProductListing) -> ProductFilter:
        """Return a filter of this kind, with values of products in the list."""
        products = listing.products
        match kind:
            case FilterKind.NONE:
                return NO_FILTER
            case FilterKind.CATEGORIES:
                categories = dict.fromkeys(product.category.id for product in products)
                return ProductFilter(category_ids=tuple(categories)[:2])
            case FilterKind.BRAND:
                # The rarest brand, so that the filter removes something.
                brands = Counter(product.brand.id for product in products)
                fewest = min(brands.values())
                rarest = next(brand for brand, count in brands.items() if count == fewest)
                return ProductFilter(brand_id=rarest)
            case FilterKind.PRICES:
                prices = sorted({product.price for product in products})
                quarter = len(prices) // 4
                return ProductFilter(
                    prices=PriceRange(lowest=prices[quarter], highest=prices[-quarter - 1])
                )
            case FilterKind.ECO_FRIENDLY:
                return ProductFilter(eco_friendly=True)

    @staticmethod
    def combine(combination: FilterCombination, listing: ProductListing) -> ProductFilter:
        """Return a combination with the IDs that its names have in the list."""
        categories = {product.category.name: product.category.id for product in listing.products}
        brands = {product.brand.name: product.brand.id for product in listing.products}
        return ProductFilter(
            category_ids=tuple(categories[name] for name in combination.categories),
            brand_id=None if combination.brand is None else brands[combination.brand],
            prices=combination.prices,
            eco_friendly=combination.eco_friendly,
        )

    @staticmethod
    def expect(filters: ProductFilter, listing: ProductListing) -> ProductListing:
        """Return what the filters must leave of a list.

        Verifies that something is left and that every filter removes something. Otherwise the
        test would pass although the shop ignores a filter.
        """
        expected = listing.matching(filters)
        Verify.value(expected.products, Check.PRODUCTS).differs_from([])
        for looser in filters.loosened():
            Verify.value(listing.matching(looser).total, Check.LOOSER_COUNT).differs_from(
                expected.total
            )
        return expected
