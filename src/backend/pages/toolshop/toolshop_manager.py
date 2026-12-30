"""The one way for tests to reach the pages of the Toolshop API."""

from dataclasses import dataclass, field

from src.backend.pages.toolshop.cart_page import CartPage
from src.backend.pages.toolshop.categories_page import CategoriesPage
from src.backend.pages.toolshop.favorites_page import FavoritesPage
from src.backend.pages.toolshop.invoices_page import InvoicesPage
from src.backend.pages.toolshop.messages_page import MessagesPage
from src.backend.pages.toolshop.payment_page import PaymentPage
from src.backend.pages.toolshop.postcode_lookup_page import PostcodeLookupPage
from src.backend.pages.toolshop.products_page import ProductsPage
from src.backend.pages.toolshop.users_page import UsersPage
from utilities.integrations.playwright_utils.playwright_api import ApiClient


@dataclass(slots=True)
class ToolshopApiManager:
    """Constructs the pages of the shop's API, which share one client."""

    api: ApiClient
    products: ProductsPage = field(init=False)
    categories: CategoriesPage = field(init=False)
    cart: CartPage = field(init=False)
    payment: PaymentPage = field(init=False)
    postcode_lookup: PostcodeLookupPage = field(init=False)
    invoices: InvoicesPage = field(init=False)
    favorites: FavoritesPage = field(init=False)
    messages: MessagesPage = field(init=False)
    users: UsersPage = field(init=False)

    def __post_init__(self) -> None:
        self.products = ProductsPage(self.api)
        self.categories = CategoriesPage(self.api)
        self.cart = CartPage(self.api)
        self.payment = PaymentPage(self.api)
        self.postcode_lookup = PostcodeLookupPage(self.api)
        self.invoices = InvoicesPage(self.api)
        self.favorites = FavoritesPage(self.api)
        self.messages = MessagesPage(self.api)
        self.users = UsersPage(self.api)
