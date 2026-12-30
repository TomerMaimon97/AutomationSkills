"""Test data for test cases."""

import secrets
from pathlib import Path

from resources.test_data.server import unsigned_token
from resources.types.attack import Injection
from resources.types.test_runner.cases_page import NewCase
from utilities.integrations.pandas_utils.pandas_table import PandasTable
from utilities.types.json import Json

PAGE_NAME = "website-test"
LEVEL_FILTER = "Level"
OWN_LEVEL = "UI"
OTHER_LEVEL = "API"
WRONG_PAGE_NAME = "Not a page"
WRONG_FIELD = "Page:"
# About as long as the search waits, in milliseconds, when letters were once lost.
TYPING_PAUSE = 300
FORGED_TOKEN = unsigned_token("local-owner")
MARKUP = "<img src=x onerror=\"document.title='run'\"><b>bold</b>"
UNAVAILABLE_TEXT = "The database does not answer."
UNAVAILABLE: Json = {"detail": UNAVAILABLE_TEXT}


class CaseFactory:
    """Makes test cases with a title that nobody else uses. Nothing is stored."""

    _title = "Made-up case {unique}"

    def title(self) -> str:
        """Return a new title."""
        return self._title.format(unique=secrets.token_hex(6))

    def build(self) -> NewCase:
        """Return a new case."""
        return NewCase(title=self.title(), page=PAGE_NAME)

    def with_markup(self) -> NewCase:
        """Return a new case whose title and description hold markup."""
        return NewCase(title=f"{self.title()} {MARKUP}", page=PAGE_NAME, description=MARKUP)


# --- Penetration-test data -------------------------------------------------

# SQL injection strings tried through the cases search. TC-0590.
_INJECTIONS = PandasTable(Path(__file__).with_name("cases_page_injections.csv"), Injection).rows()
CASE_INJECTIONS: tuple[tuple[str, str], ...] = tuple((case.name, case.text) for case in _INJECTIONS)

# A write method hidden in an override header, which the server must ignore. TC-0588.
HIDDEN_METHOD = "PUT"

# A website that is not Test Runner, used as a forged Origin and Host. TC-0589.
FOREIGN_ORIGIN = "https://evil.example"
FOREIGN_HOST = "evil.example"

# Encoded path-traversal requests, and a sign that /etc/passwd was served. TC-0591.
TRAVERSAL_PATHS = (
    "/api/../../../../etc/passwd",
    "/api/cases/%2e%2e%2f%2e%2e%2f%2e%2e%2fetc%2fpasswd",
    "/api/%2e%2e/%2e%2e/etc/passwd",
)
TRAVERSAL_SIGN = "root:"
