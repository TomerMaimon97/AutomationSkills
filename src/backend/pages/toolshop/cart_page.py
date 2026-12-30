"""The cart page of the Toolshop API."""

from dataclasses import dataclass

from resources.messages import Step
from resources.names import ApiPath
from resources.types.toolshop.cart_page import Location
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_api import ApiClient
from utilities.types.json import Json
from utilities.types.response import Response


@dataclass(frozen=True, slots=True)
class CartPage:
    """Calls about carts, which need no sign-in. Tests decide what to check in the responses."""

    api: ApiClient

    def create(self, location: Location | None = None) -> Response:
        """Create an empty cart, with a location if one is given."""
        with AllureReport.step(Step.CREATE_CART):
            return self.api.post(ApiPath.CARTS, location.as_json() if location else None)

    def read(self, cart_id: str) -> Response:
        """Read a cart and its contents."""
        with AllureReport.step(Step.READ_CART):
            return self.api.get(ApiPath.CART.format(cart_id=cart_id))

    def add(self, cart_id: str, product_id: str, quantity: Json = 1) -> Response:
        """Add a product. A quantity of ``None`` is left out."""
        with AllureReport.step(Step.ADD_TO_CART.format(product_id=product_id, quantity=quantity)):
            return self.api.post(
                ApiPath.CART.format(cart_id=cart_id), self._line(product_id, quantity)
            )

    def add_with_fields(self, cart_id: str, product_id: str, extra: dict[str, Json]) -> Response:
        """Add a product while sending extra fields, such as a price or discount, to tamper."""
        with AllureReport.step(Step.TAMPER_CART.format(product_id=product_id)):
            return self.api.post(
                ApiPath.CART.format(cart_id=cart_id),
                {"product_id": product_id, "quantity": 1, **extra},
            )

    def change_quantity(self, cart_id: str, product_id: str, quantity: Json) -> Response:
        """Replace the quantity of a product. A quantity of ``None`` is left out."""
        with AllureReport.step(
            Step.CHANGE_QUANTITY.format(product_id=product_id, quantity=quantity)
        ):
            return self.api.put(
                ApiPath.CART_QUANTITY.format(cart_id=cart_id), self._line(product_id, quantity)
            )

    def remove(self, cart_id: str, product_id: str) -> Response:
        """Remove a product from a cart."""
        with AllureReport.step(Step.REMOVE_FROM_CART.format(product_id=product_id)):
            return self.api.delete(
                ApiPath.CART_PRODUCT.format(cart_id=cart_id, product_id=product_id)
            )

    def delete(self, cart_id: str) -> Response:
        """Delete a cart."""
        with AllureReport.step(Step.DELETE_CART):
            return self.api.delete(ApiPath.CART.format(cart_id=cart_id))

    @staticmethod
    def _line(product_id: str, quantity: Json) -> Json:
        line: dict[str, Json] = {"product_id": product_id}
        return line if quantity is None else {**line, "quantity": quantity}
