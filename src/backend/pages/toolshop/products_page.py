"""The products page of the Toolshop API."""

from collections.abc import Mapping
from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.products_page import ProductFilter, ProductKind, ProductSort
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.json import Json
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class ProductsPage:
    """Calls that read products. Tests decide what to check in the responses."""

    api: ApiClient

    def list_kind(self, kind: ProductKind) -> Response:
        """Return the first page of products of one kind. Ordinary ones are not filtered."""
        with AllureReport.step(Step.LIST_PRODUCTS.format(kind=kind)):
            return self.api.get(ApiPath.PRODUCTS, kind.filters)

    def list_page(
        self,
        filters: ProductFilter,
        page: int,
        *,
        sort: ProductSort | None = None,
        main_category: str | None = None,
    ) -> Response:
        """Return one page of the list. A main category is chosen by its name in addresses."""
        query = filters.as_query()
        if sort is not None:
            query["sort"] = sort
        if main_category is not None:
            query["by_category_slug"] = main_category
        with AllureReport.step(Step.LIST_PRODUCT_PAGE.format(page=page, query=query)):
            return self.api.get(ApiPath.PRODUCTS, {**query, "page": page})

    def list_related(self, product_id: str | int) -> Response:
        """List the products that a product's own page suggests."""
        with AllureReport.step(Step.LIST_RELATED.format(product_id=product_id)):
            return self.api.get(ApiPath.RELATED_PRODUCTS.format(product_id=product_id))

    def search(self, text: str, page: int = 1) -> Response:
        """Search for products by text, and return one page of the results."""
        with AllureReport.step(Step.SEARCH_API.format(text=text)):
            return self.api.get(ApiPath.PRODUCT_SEARCH, {"q": text, "page": page})

    def list_raw(self, params: Mapping[str, str | int]) -> Response:
        """List products with raw query parameters, to probe injection in sort or filter."""
        with AllureReport.step(Step.PROBE_PRODUCTS.format(params=params)):
            return self.api.get(ApiPath.PRODUCTS, params)

    def create(self, product: Json, token: str | None) -> Response:
        """Try to create a product, which only an administrator may do."""
        with AllureReport.step(Step.CREATE_PRODUCT):
            return self.api.post(ApiPath.PRODUCTS, product, token=token)

    def delete(self, product_id: str, token: str | None) -> Response:
        """Try to delete a product, which only an administrator may do."""
        with AllureReport.step(Step.DELETE_PRODUCT.format(product_id=product_id)):
            return self.api.delete(ApiPath.PRODUCT.format(product_id=product_id), token=token)
