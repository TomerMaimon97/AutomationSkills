"""Setup of carts for the Toolshop tests."""

from collections import Counter
from decimal import Decimal

from resources.messages import Check, Failure
from resources.types.toolshop.cart_page import (
    NO_LOCATION_DISCOUNT,
    Basket,
    Location,
    LocationDiscount,
)
from resources.types.toolshop.products_page import ProductKind
from src.backend.pages.toolshop.cart_page import CartPage
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.types.toolshop.cart_page import Cart, CartEntry, FilledCart, NewCart
from src.backend.types.toolshop.products_page import Catalog, CatalogProduct
from utilities.verifications.verify import Verify


class CartBuilder:
    """Makes carts through the API, with products chosen by kind and never by ID.

    Example:
        cart = toolshop.carts.fill(RENTAL_WITH_ORDINARY)
    """

    def __init__(self, products_page: ProductsPage, cart_page: CartPage) -> None:
        self._products_page = products_page
        self._cart_page = cart_page
        # Listing products is slow, and tests never change them.
        self._listed: dict[ProductKind, list[CatalogProduct]] = {}

    def products(self, kind: ProductKind, count: int = 1) -> list[CatalogProduct]:
        """Return this many different products of a kind, or fail if the shop has too few."""
        suitable = self._list(kind)
        if len(suitable) < count:
            raise LookupError(
                Failure.TOO_FEW_PRODUCTS.format(found=len(suitable), kind=kind, needed=count)
            )
        return suitable[:count]

    def location_discount(self, location: Location | None) -> LocationDiscount:
        """Return the discount that the shop gives a location. No rule for it is documented."""
        if location is None:
            return NO_LOCATION_DISCOUNT
        (product,) = self.products(ProductKind.ORDINARY)
        cart = self.fill_with(CartEntry(product=product, quantity=1), location=location)
        (line,) = self.read(cart.id).cart_items
        percentage = line.discount_percentage or Decimal(0)
        Verify.value(percentage, Check.LINE_DISCOUNTS).differs_from(Decimal(0))
        return LocationDiscount(percentage=percentage)

    def empty(self, location: Location | None = None) -> str:
        """Create an empty cart, and return its ID."""
        created = Verify.response(self._cart_page.create(location)).has_status(201)
        return created.fits(NewCart).id

    def fill(self, basket: Basket) -> FilledCart:
        """Create a cart with a basket's products, and return what it should hold."""
        needed = Counter(line.kind for line in basket.lines)
        chosen = {kind: iter(self.products(kind, count)) for kind, count in needed.items()}
        entries = [
            CartEntry(product=next(chosen[line.kind]), quantity=line.quantity)
            for line in basket.lines
        ]
        return self.fill_with(*entries, location=basket.location)

    def fill_rounded(self, basket: Basket, discount: LocationDiscount) -> FilledCart:
        """Fill a cart so that rounding each unit price gives another sum than rounding the total.

        The basket needs an ordinary product, whose price is chosen for this.
        """
        ordinary = next(line for line in basket.lines if line.kind is ProductKind.ORDINARY)
        rounded = [
            product
            for product in self._list(ProductKind.ORDINARY)
            if discount.shows_rounding(product.price, ordinary.quantity)
        ]
        Verify.value(rounded, Check.ROUNDED_PRODUCTS).differs_from([])
        entries = [
            CartEntry(
                product=rounded[0] if line is ordinary else self.products(line.kind)[0],
                quantity=line.quantity,
            )
            for line in basket.lines
        ]
        return self.fill_with(*entries, location=basket.location)

    def fill_with(self, *entries: CartEntry, location: Location | None = None) -> FilledCart:
        """Create a cart with chosen products, and return what it should hold."""
        cart_id = self.empty(location)
        for entry in entries:
            added = self._cart_page.add(cart_id, entry.product.id, entry.quantity)
            Verify.response(added).has_status(200)
        return FilledCart(id=cart_id, entries=entries)

    def read(self, cart_id: str) -> Cart:
        """Read a cart back."""
        return Verify.response(self._cart_page.read(cart_id)).has_status(200).fits(Cart)

    def _list(self, kind: ProductKind) -> list[CatalogProduct]:
        if kind not in self._listed:
            answer = Verify.response(self._products_page.list_kind(kind)).has_status(200)
            products = answer.fits(Catalog).data
            self._listed[kind] = [product for product in products if product.suits(kind)]
        return self._listed[kind]
