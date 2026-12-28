"""Test data for bugs."""

import secrets

from resources.types.test_runner.bugs_page import NewBug

PAGE_NAME = "website-test"
SEVERITY_FILTER = "Severity"
OWN_SEVERITY = "High"
OTHER_SEVERITY = "Low"
SOURCE_FILTER = "Source"
OWN_SOURCE = "Database"
OTHER_SOURCE = "API"


class BugFactory:
    """Makes bugs with a title that nobody else uses. Nothing is stored."""

    _title = "Made-up bug {unique}"

    def title(self) -> str:
        """Return a new title."""
        return self._title.format(unique=secrets.token_hex(6))

    def build(self) -> NewBug:
        """Return a new bug."""
        return NewBug(title=self.title(), page=PAGE_NAME)
