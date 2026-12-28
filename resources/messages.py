"""Text shown to people. Fill the placeholders with ``.format(...)``."""

from enum import StrEnum


class PolicyMessage(StrEnum):
    """Why a test or run is not allowed."""

    TARGET = "{site}/{name}"
    NOT_AVAILABLE = "{target} is not available"
    PROD_SAFE_ONLY = "{target} only runs tests marked prod_safe"
    PRIVATE_ONLY = "{target} is public, so tests marked {marker} do not run on it"
    NO_DATABASE = "{name} is not set, so there is no database to test"
    DATABASE_IS_LOCAL = "tests change the database, so they only use one on this computer"
    NO_LOAD = "{target} does not allow load tests"
    LOAD_IS_LOCAL = "load tests run only against this computer, not {url}"
    MISSING_FEATURES = "{target} does not support: {features}"
    TOO_MANY_WORKERS = "{target} allows at most {limit} parallel workers, not {workers}"


class ConfigMessage(StrEnum):
    """What is wrong with the configuration."""

    UI_URL_REQUIRED = "ui_url is required unless the environment is unavailable"
    PRIVATE_IS_LOCAL = "a private environment must use a local address, not {url}"
    LOAD_IS_PRIVATE = "allows_load is only for a private environment"
    NOT_YAML = "{path} is not valid YAML: {error}"
    UNKNOWN_ENVIRONMENT = "Unknown environment: {site}/{name}"
    NOT_A_MAPPING = "{path} must contain a mapping"
    INVALID = "{path} is invalid: {error}"


class OptionHelp(StrEnum):
    """Pytest command-line text."""

    SITE = "Site under test (default: {default})"
    ENVIRONMENT = "staging, preprod or prod (default: {default})"
    HEADER = "target: {site}/{name} ({label})"


class Step(StrEnum):
    """Names of steps in the Allure report."""

    OPEN_PAGE = "Open {path}"
    SEARCH_SHOP = "Search the shop for {text!r}"
    SEARCH_API = "Search the API for {text!r}"
    REGISTER = "Register a new account"
    LOG_IN = "Sign in with an email and password"
    LOG_IN_WITH_CODE = "Complete the sign-in with a TOTP code"
    READ_ACCOUNT = "Read the signed-in account"
    LOG_OUT = "Sign out"
    FORGOT = "Request a new password"
    USE_SESSION = "Continue with a session that already exists"
    SET_UP_TOTP = "Set up TOTP"
    VERIFY_TOTP = "Turn on TOTP with a first code"
    MOCK = "Mock {url}"
    SCAN = "Scan the page for accessibility problems"
    LOAD = "Send load from {users} visitors for {seconds} seconds"
    STATUS = "Verify status is {expected}"
    MODEL = "Verify data matches {model}"
    EACH = "Verify each: {description}"
    EQUAL = "Verify {description} is {expected!r}"
    DIFFERENT = "Verify {description} is not {unwanted!r}"
    INCLUDED = "Verify {item!r} is included"
    EXCLUDED = "Verify {item!r} is not included"
    TEXT_CONTAINED = "Verify {description} contains {text!r}"
    TEXTS = "Verify {description} are {texts!r}"
    VISIBLE = "Verify {description} is visible"
    COUNT = "Verify number of {description} is {count}"
    FOCUSED = "Verify {description} has the keyboard focus"


class Attachment(StrEnum):
    """Names of data attached to the Allure report."""

    VIOLATIONS = "Accessibility problems"
    LOAD = "Load result, times in milliseconds"


class Check(StrEnum):
    """What a verification looks at, as named in reports."""

    VALUE = "value"
    PRODUCT_IDS = "product IDs"
    PRODUCTS = "products on the page"
    TOTAL = "total number of products"
    SEARCH_CAPTION = "search caption"
    PRODUCT_NAMES = "product names"
    KNOWN_PRODUCT = "known product"
    OTHER_PRODUCTS = "products that do not match"
    NO_RESULTS = "no-results message"
    CATEGORY_FILTERS = "category filters"
    NEW_VIOLATIONS = "new severe accessibility problems"
    REQUESTS = "number of requests"
    FAILED_REQUESTS = "number of failed requests"
    ERROR = "error message"
    BODY = "response body"
    SUCCESS = "success"
    EXPIRES_IN = "session length in seconds"
    EMAIL = "email"
    REQUIRES_TOTP = "whether a TOTP code is required"
    PATH = "path"
    PAGE_TITLE = "page title"
    ACCOUNT_MENU = "account menu"
    EMAIL_FIELD = "email field"
    PASSWORD_FIELD = "password field"  # noqa: S105 - a label, not a password
    CODE_FIELD = "TOTP code field"
    SESSION_STORED = "whether the browser stores a token"
    SESSION_SENT = "whether the request carries the expected token"
    CONFIRMATION = "confirmation message"
    READABLE = "is a sentence, not the key of a text"
    PINNED = "commit is a full hash"
    ONE_TESTCASE = "test has one valid test case ID"
    UNKNOWN_CASES = "test case IDs in tests that the starting data lacks"
    HISTORY = "versions, newest first"
    ANSWER = "answer"
    HEADERS = "response headers"
    PROTECTED_TABLES = "tables with row-level security"
    UNDOCUMENTED_DEFECTS = "known defects that the starting data lacks"
    REPEATED_TESTCASES = "test case IDs used more than once"
    CROWDED_FILES = "files with more than one class"
    MISPLACED_FILES = "files in the tests folder that are not tests or fixtures"
    DIRECT_VERIFIERS = "files that import a verifier without Verify"


class Failure(StrEnum):
    """Why a verification failed."""

    STATUS = "expected {expected}, got {actual} from {url}: {body}"
    NO_DATABASE = "could not connect to the database ({problem}); check its address"
    LOAD = "Locust ended without a result: {output}"
    MODEL = "data does not match {model}: {problems}"
    FIELD = "{field}: {problem}"
    BAD_BASE32 = "the TOTP secret is not valid Base32"
    HIDDEN_INPUT = "could not enter a secret text: {reason}"
    NO_ANSWER = "{method} {path} got no answer: {reason}"
    EMPTY = "nothing to verify: {description}"
    EACH = "{failed} of {total} failed: {description}. Failing: {items}"
    EQUAL = "{description}: expected {expected!r}, got {actual!r}"
    DIFFERENT = "{description}: expected anything except {unwanted!r}"
    INCLUDED = "expected {item!r} in {items!r}"
    EXCLUDED = "did not expect {item!r} in {items!r}"
    KNOWN_DEFECT = "{defect}: {failure}"
    DEFECT_GONE = "{defect} no longer happens: remove KnownDefect and close the bug in Test Runner"
    SOFT_ITEM = "- {failure}"
    SOFT_SUMMARY = "{count} verifications failed:\n{details}"


class ServerMessage(StrEnum):
    """Answers of the Test Runner server when it refuses something."""

    CONTROL_CHARACTERS = "control characters are not allowed"
    NOT_FOUND = "There is nothing with this ID."
    CONFLICT = "This was changed after you opened it. Reload it and try again."
    SIGN_IN = "Sign in to do this."
    OWNER_ONLY = "Only the owner of this site can do this."
    TOO_MANY = "Too many requests. Wait a minute and try again."
    TOO_LARGE = "This is too much data."
    INVALID = "Some of this data is not valid."
    UNAVAILABLE = "The database does not answer. Try again in a minute."
    LOCAL_ONLY = "{name} must point to a database on this computer"
    MISSING = "{name} is not set"
    PUBLISHABLE_KEY = "SUPABASE_KEY must be the publishable key, because browsers receive it"


class ScriptMessage(StrEnum):
    """Output of the command-line scripts."""

    FILE_TOO_LONG = "{path} has {lines} lines (max {limit})"
    FILE_GETTING_LONG = "{path} has {lines} lines (aim for {limit})"
    FUNCTION_TOO_LONG = "{path}:{line} function '{name}' has {lines} lines (max {limit})"
    WARNING = "warning: {text}"
    ERROR = "error: {text}"
    INSTALLED = "installed {names}"
    SCHEMA_UPDATED = "applied {count} database changes"
    IMPORTED = "added {count} test cases and bugs"
    EXPORTED = "wrote {count} test cases and bugs"
