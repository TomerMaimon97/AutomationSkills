"""Names shared by the code, the configuration and the command line."""

from enum import StrEnum

ENCODING = "utf-8"
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1"})
HIDDEN_VALUE = "***"
TEST_ID_ATTRIBUTE = "data-test"
LOG_NAME = "automation"
# pyproject.toml has the same formats for pytest.
LOG_FORMAT = "%(asctime)s %(levelname)-7s %(message)s"
LOG_TIME_FORMAT = "%H:%M:%S"
# Patterns for the keys whose values never reach a report or the log.
SECRET_WORDS = (
    "password",
    "secret",
    "token",
    "authorization",
    "cookie",
    "cvv",
    "card_number",
    "account_number",
    "validation_code",
    "^totp$",
    "qr_?code",
)
# Signs that an answer leaked how the server is built: a stack trace, a query or a path.
# A penetration test fails when it finds one of these in a body.
INTERNAL_LEAK_SIGNS = frozenset(
    {
        "Traceback (most recent call last)",
        "Stack trace:",
        "SQLSTATE",
        "SQL syntax",
        "syntax error at or near",
        "PDOException",
        "QueryException",
        "Illuminate\\",
        "psycopg",
        "sqlalchemy",
        ".php on line",
        "/var/www",
    }
)
# The WCAG rules that axe checks, and the impacts that fail a test.
WCAG_TAGS = ("wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa")
SEVERE_IMPACTS = frozenset({"serious", "critical"})
# Requests with other methods may change something. QUERY is a search with a body.
READING_METHODS = frozenset({"GET", "HEAD", "OPTIONS", "QUERY"})
# Cloudflare answers these itself, for its statistics and bot check. They never reach the site.
CLOUDFLARE_PATH = "/cdn-cgi/"
DATACLASS = "dataclass"
# Page objects and components are dataclasses with a folder of their own.
DATACLASS_HOMES = frozenset({"types", "pages", "components"})
# Small data types and enums share a file there, one subject per file.
SHARED_FILE_HOMES = frozenset({"types", "resources"})
ERROR_SUFFIX = "Error"
VERIFICATIONS = "utilities.verifications"
VERIFICATION_MANAGER = "utilities.verifications.verify"
# The modules of the pages of a site, and of the manager that constructs them.
SITE_PAGE = r"src\.(backend\.)?pages\.(saucedemo|test_runner|toolshop)\.\w+"
# Its fixture stops real orders on public sites, so only that fixture may construct it.
GUARDED_PAGE = "src.pages.toolshop.checkout_page"
CODE_FOLDERS = ("resources", "src", "test_runner", "tests", "utilities")
PYTHON_FILES = "*.py"
PAGE_FILE = r"(test_)?\w+_page\.py"
# The manager of the pages lies beside them, and is named after its site.
PAGE_MANAGER = r"src/(backend/)?pages/(?P<site>\w+)/(?P=site)_manager\.py"
TABLES = "*.csv"
# A table is named after the page that it belongs to, and then after what it holds.
PAGE_TABLE = r"(?P<page>\w+?_page)_\w+\.csv"
PACKAGE_FILE = "__init__.py"
INDEX_PAGE = "index.html"
TESTS_FOLDER = "tests"
TEST_PREFIX = "test"
TEST_FILE = r"test_\w+\.py|conftest\.py"
TESTCASE_MARK = r"pytest\.mark\.testcase\('(?P<id>TC-\d{4,})'\)"


class SiteName(StrEnum):
    """Sites under test."""

    TOOLSHOP = "toolshop"
    SAUCEDEMO = "saucedemo"
    TEST_RUNNER = "test_runner"


class EnvironmentName(StrEnum):
    """Environments, in the order they are shown."""

    STAGING = "staging"
    PREPROD = "preprod"
    PROD = "prod"


class SuiteName(StrEnum):
    """Suites that need special treatment in code."""

    LOAD = "load"


class Marker(StrEnum):
    """Pytest markers that the code reads."""

    PROD_SAFE = "prod_safe"
    INTRUSIVE = "intrusive"
    PRIVATE_ONLY = "private_only"
    LOAD = "load"
    REQUIRES_FEATURE = "requires_feature"
    TESTCASE = "testcase"
    RETRIES = "flaky"


class Defect(StrEnum):
    """Known defects that tests hit. Test Runner has the steps."""

    LOGIN_SIGN_OUT = "LOGIN-DEFECT-01"
    LOGIN_CONFIRMATION = "LOGIN-DEFECT-02"
    LOGIN_TOTP_COUNT = "LOGIN-DEFECT-04"
    HOME_UNSORTED_PAGES = "HOME-DEFECT-02"
    HOME_LATE_FIRST_LIST = "HOME-DEFECT-01"
    HOME_LATE_FILTER = "HOME-DEFECT-03"
    HOME_SORTED_PAGE_BUTTONS = "HOME-DEFECT-06"
    HOME_PAGES_BY_KEYBOARD = "HOME-DEFECT-07"
    CATEGORY_CARRIED_PAGE = "CATEGORY-DEFECT-01"
    CATEGORY_UNSORTED_PAGES = "CATEGORY-DEFECT-02"
    CATEGORY_OLD_CHOICES = "CATEGORY-DEFECT-03"
    CATEGORY_PRICE_DECIMALS = "CATEGORY-DEFECT-04"
    CATEGORY_NEXT_PAGE = "CATEGORY-DEFECT-05"
    CATEGORY_SORTED_PAGE_BUTTONS = "CATEGORY-DEFECT-06"
    PRODUCT_DOUBLE_CLICK = "PRODUCT-DEFECT-01"
    CART_LOCATION = "CART-DEFECT-03"
    CHECKOUT_REPEATED_ORDER = "CHECKOUT-DEFECT-01"
    SAUCE_EMPTY_CART = "SAUCECHECKOUT-DEFECT-01"
    CHECKOUT_REFUSED_ORDER = "CHECKOUT-DEFECT-02"
    CHECKOUT_STALE_APPROVAL = "CHECKOUT-DEFECT-03"
    CHECKOUT_HOUSE_NUMBER = "CHECKOUT-DEFECT-05"
    CHECKOUT_UNTOUCHED_PAYMENT = "CHECKOUT-DEFECT-07"
    CHECKOUT_CARD_SHOWN = "CHECKOUT-DEFECT-08"
    CHECKOUT_REMOVE_BY_KEYBOARD = "CHECKOUT-DEFECT-10"
    ACCOUNT_REPLY = "ACCOUNT-DEFECT-01"
    ACCOUNT_MESSAGE_STATUS = "ACCOUNT-DEFECT-02"
    ACCOUNT_FAVORITE_READ = "ACCOUNT-DEFECT-03"
    ACCOUNT_HOUSE_NUMBER = "ACCOUNT-DEFECT-04"
    ACCOUNT_FAVORITE_REMOVAL = "ACCOUNT-DEFECT-05"
    ACCOUNT_ORDER_STATUS = "ACCOUNT-DEFECT-07"
    ACCOUNT_PROTECTED_FIELDS = "ACCOUNT-DEFECT-08"
    CONTACT_REFUSED_FILE = "CONTACT-DEFECT-01"
    CONTACT_ATTACHMENT = "CONTACT-DEFECT-02"
    CONTACT_MISSING_EMAIL = "CONTACT-DEFECT-04"
    CONTACT_LOST_CLICK = "BUG-0008"
    REGISTER_SHORTEST_LENGTH = "REGISTER-DEFECT-01"
    REGISTER_MISSING_SYMBOL = "REGISTER-DEFECT-02"
    REGISTER_UNNAMED_BUTTON = "REGISTER-DEFECT-03"
    REGISTER_NESTED_LIST = "REGISTER-DEFECT-04"
    REGISTER_HOUSE_NUMBER = "REGISTER-DEFECT-05"
    REGISTER_SERVER_ERROR = "REGISTER-DEFECT-06"


class Fixture(StrEnum):
    """Fixtures that the managers of the sites, or the code, ask for by name."""

    ENVIRONMENT = "environment"
    NETWORK = "network"
    BROWSER_PAGE = "browser_page"
    BROWSER_NAME = "browser_name"
    TOOLSHOP_API = "toolshop_api"
    CART_BUILDER = "cart_builder"
    CHECKOUT_PAGE = "checkout_page"
    RUNNER_API = "runner_api"
    SAUCE = "sauce"
    TOOLSHOP = "toolshop"
    RUNNER = "runner"


# Each site's one way in. A test asks for its manager, and not for the manager's parts.
SITE_MANAGERS = frozenset({Fixture.SAUCE, Fixture.TOOLSHOP, Fixture.RUNNER})
MANAGER_PARTS = frozenset(
    {
        Fixture.ENVIRONMENT,
        Fixture.NETWORK,
        Fixture.BROWSER_PAGE,
        Fixture.TOOLSHOP_API,
        Fixture.CART_BUILDER,
        Fixture.CHECKOUT_PAGE,
        Fixture.RUNNER_API,
    }
)
# The folders of the tests that use a browser.
BROWSER_TESTS = frozenset({"accessibility", "e2e", "ui"})


class Option(StrEnum):
    """Pytest options that the code adds or reads."""

    GROUP = "automation"
    SITE = "--site"
    ENVIRONMENT = "--env"
    SUITE = "--suite"
    TEST_CASE = "--testcase"
    RETRIES = "--retries"
    USERS = "--users"
    SPAWN_RATE = "--spawn-rate"
    RUN_TIME = "--run-time"
    WORKERS = "numprocesses"
    ALLURE_RESULTS = "allure_report_dir"
    WORKER_INPUT = "workerinput"


class EnvironmentVariable(StrEnum):
    """Settings that come from the computer, because they are secret or differ per computer."""

    DATABASE_URL = "DATABASE_URL"
    OPENROUTER_KEY = "OPENROUTER_KEY"
    UPLOAD_TOKEN = "UPLOAD_TOKEN"  # noqa: S105 - the name, not the value


# The server works without these, and leaves out what needs them.
OPTIONAL_SETTINGS = frozenset(
    {EnvironmentVariable.OPENROUTER_KEY, EnvironmentVariable.UPLOAD_TOKEN}
)


class Folder(StrEnum):
    """Folder names."""

    CONFIG = "config"
    SITES = "sites"
    RESOURCES = "resources"
    SOURCE = "src"
    UNIT_TESTS = "unit"
    FIXTURES = "fixtures"
    OUTSOURCED_SKILLS = ".claude/skills/outsource/skills"


class FileName(StrEnum):
    """File names."""

    ENVIRONMENT = "{name}.yaml"
    SUITES = "suites.yaml"
    OUTSOURCED_SKILLS = "outsourced_skills.yaml"
    STARTING_DATA = "starting_data.yaml"
    ALLURE_ENVIRONMENT = "environment.properties"
    LICENSE = "LICENSE"


class Scenario(StrEnum):
    """Load scenarios, from the project root. Importing one would load Locust."""

    TOOLSHOP_PRODUCTS = "src/pages/load/toolshop/products_page.py"


class ApiPath(StrEnum):
    """Paths of the Toolshop API."""

    PRODUCTS = "/products"
    PRODUCT = "/products/{product_id}"
    PRODUCT_SEARCH = "/products/search"
    RELATED_PRODUCTS = "/products/{product_id}/related"
    CATEGORY_TREE = "/categories/tree"
    REGISTER = "/users/register"
    LOGIN = "/users/login"
    LOGOUT = "/users/logout"
    ME = "/users/me"
    FORGOT = "/users/forgot-password"
    CHANGE_PASSWORD = "/users/change-password"  # noqa: S105 - a path, not a password
    USERS = "/users"
    USER = "/users/{user_id}"
    TOTP_SETUP = "/totp/setup"
    TOTP_VERIFY = "/totp/verify"
    CARTS = "/carts"
    CART = "/carts/{cart_id}"
    CART_QUANTITY = "/carts/{cart_id}/product/quantity"
    CART_PRODUCT = "/carts/{cart_id}/product/{product_id}"
    INVOICES = "/invoices"
    GUEST_INVOICES = "/invoices/guest"
    INVOICE_SEARCH = "/invoices/search"
    INVOICE = "/invoices/{invoice_id}"
    INVOICE_PDF = "/invoices/{invoice_id}/download-pdf"
    INVOICE_STATUS = "/invoices/{invoice_id}/status"
    FAVORITES = "/favorites"
    FAVORITE = "/favorites/{favorite_id}"
    MESSAGES = "/messages"
    MESSAGE = "/messages/{message_id}"
    MESSAGE_REPLY = "/messages/{message_id}/reply"
    MESSAGE_STATUS = "/messages/{message_id}/status"
    MESSAGE_ATTACHMENT = "/messages/{message_id}/attach-file"
    PAYMENT_CHECK = "/payment/check"
    POSTCODE_LOOKUP = "/postcode-lookup"


class ServerPath(StrEnum):
    """Paths of the Test Runner server."""

    HEALTH = "/api/health"
    SETTINGS = "/api/settings"
    LOCAL_SIGN_IN = "/api/local-sign-in"
    DASHBOARD = "/api/dashboard"
    CASES = "/api/cases"
    CASE = "/api/cases/{record_id}"
    CASE_HISTORY = "/api/cases/{record_id}/history"
    BUGS = "/api/bugs"
    BUG = "/api/bugs/{record_id}"
    BUG_HISTORY = "/api/bugs/{record_id}/history"
    CASE_RESULTS = "/api/cases/{record_id}/results"
    RUNS = "/api/runs"
    RUN = "/api/runs/{run_id}"
    ASSISTANT = "/api/assistant"


class Header(StrEnum):
    """HTTP header names that the penetration tests send or check."""

    COOKIE = "Cookie"
    ORIGIN = "Origin"
    HOST = "Host"
    METHOD_OVERRIDE = "X-HTTP-Method-Override"
    CONTENT_TYPE_OPTIONS = "x-content-type-options"
    ALLOW_ORIGIN = "access-control-allow-origin"


# The value that the content-type-options header must carry.
NOSNIFF = "nosniff"


class UrlPattern(StrEnum):
    """Browser requests that tests intercept."""

    PRODUCT_SEARCH = "**/products/search*"
    REGISTER = "**/users/register"
    # The list only, with or without a query, and none of the addresses below it.
    PRODUCT_LIST = "**/products{,?*}"
    PRODUCT = "**/products/{product_id}"
    RELATED_PRODUCTS = "**/products/{product_id}/related"
    CATEGORY_TREE = "**/categories/tree*"
    LOGIN = "**/users/login"
    REFRESH = "**/users/refresh"
    ME = "**/users/me"
    FORGOT = "**/users/forgot-password"
    CHANGE_PASSWORD = "**/users/change-password"  # noqa: S105 - a path, not a password
    PROFILE_PAGE = "**/account/profile"
    CASES = "**/api/cases?*"
    DASHBOARD = "**/api/dashboard"
    SETTINGS = "**/api/settings"
    ASSISTANT = "**/api/assistant"
    # The page /account/invoices ends the same way, so this names the API too.
    INVOICES = "{api}/invoices*"
    # The same goes for the page /account/favorites.
    FAVORITES = "{api}/favorites"
    MESSAGES = "**/messages"
    MESSAGE_ATTACHMENT = "**/messages/*/attach-file"
    ANY = "**/*"
    # Orders of guests and of customers.
    ORDERS = "**/invoices**"
    PAYMENT_CHECK = "**/payment/check"
    PAYMENT_CHECK_OR_ORDER = "**/{payment/check,invoices,invoices/guest}"
    POSTCODE_LOOKUP = "**/postcode-lookup*"
    CARTS = "**/carts"
    CART = "**/carts/{cart_id}"
    CART_QUANTITY = "**/carts/*/product/quantity"


class Key(StrEnum):
    """Keyboard keys, as Playwright names them."""

    TAB = "Tab"
    ENTER = "Enter"
    ESCAPE = "Escape"
    LEFT = "ArrowLeft"
    RIGHT = "ArrowRight"
    PAGE_UP = "PageUp"
    PAGE_DOWN = "PageDown"


class StorageKey(StrEnum):
    """Names that the shop uses in the browser's storage."""

    # In local storage, which all tabs share.
    SESSION = "auth-token"
    # In session storage, which each tab has for itself.
    CART = "cart_id"


class ReportField(StrEnum):
    """Labels in the environment section of the Allure report."""

    SITE = "Site"
    ENVIRONMENT = "Environment"
    STATUS = "Status"
    COMMIT = "Commit"
    UI = "UI"
    API = "API"
