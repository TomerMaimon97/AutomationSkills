"""The one way for tests to reach the Toolshop pages, except the checkout."""

from dataclasses import dataclass, field

from src.pages.toolshop.account_page import AccountPage
from src.pages.toolshop.category_page import CategoryPage
from src.pages.toolshop.contact_page import ContactPage
from src.pages.toolshop.favorites_page import FavoritesPage
from src.pages.toolshop.forgot_password_page import ForgotPasswordPage
from src.pages.toolshop.home_page import HomePage
from src.pages.toolshop.invoice_page import InvoicePage
from src.pages.toolshop.invoices_page import InvoicesPage
from src.pages.toolshop.login_page import LoginPage
from src.pages.toolshop.messages_page import MessagesPage
from src.pages.toolshop.product_page import ProductPage
from src.pages.toolshop.profile_page import ProfilePage
from src.pages.toolshop.register_page import RegisterPage
from src.pages.toolshop.rentals_page import RentalsPage
from utilities.integrations.playwright_utils.playwright_page import BrowserPage


@dataclass(slots=True)
class ToolshopPages:
    """Constructs the pages of the shop, which share one browser tab. None is opened yet.

    The checkout is missing on purpose. Tests get it only from the ``checkout_page`` fixture,
    which stops real orders on public sites.
    """

    page: BrowserPage
    home: HomePage = field(init=False)
    category: CategoryPage = field(init=False)
    rentals: RentalsPage = field(init=False)
    product: ProductPage = field(init=False)
    contact: ContactPage = field(init=False)
    login: LoginPage = field(init=False)
    register: RegisterPage = field(init=False)
    forgot_password: ForgotPasswordPage = field(init=False)
    account: AccountPage = field(init=False)
    profile: ProfilePage = field(init=False)
    favorites: FavoritesPage = field(init=False)
    messages: MessagesPage = field(init=False)
    invoices: InvoicesPage = field(init=False)
    invoice: InvoicePage = field(init=False)

    def __post_init__(self) -> None:
        self.home = HomePage(self.page)
        self.category = CategoryPage(self.page)
        self.rentals = RentalsPage(self.page)
        self.product = ProductPage(self.page)
        self.contact = ContactPage(self.page)
        self.login = LoginPage(self.page)
        self.register = RegisterPage(self.page)
        self.forgot_password = ForgotPasswordPage(self.page)
        self.account = AccountPage(self.page)
        self.profile = ProfilePage(self.page)
        self.favorites = FavoritesPage(self.page)
        self.messages = MessagesPage(self.page)
        self.invoices = InvoicesPage(self.page)
        self.invoice = InvoicePage(self.page)
