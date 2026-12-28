"""Test data for test cases."""

import secrets

from resources.test_data.server import unsigned_token
from resources.types.test_runner.cases_page import NewCase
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
