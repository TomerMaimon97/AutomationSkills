"""Bugs."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from pydantic import ConfigDict, Field, with_config

from resources.names import EnvironmentName, SiteName
from test_runner.server.types.record import RecordSearch
from test_runner.server.types.text import Identifier, LongText, SearchText, Slug, Title


class Severity(StrEnum):
    """How much harm a bug does."""

    UNRATED = "unrated"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BugSource(StrEnum):
    """The part of the tested site that is at fault, as far as we know."""

    UNKNOWN = "unknown"
    UI = "ui"
    API = "api"
    DATABASE = "database"
    INFRASTRUCTURE = "infrastructure"


class BugStatus(StrEnum):
    """Where a bug is on its way to being solved."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    FIXED = "fixed"
    WONT_FIX = "wont_fix"


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class BugContent:
    """The part of a bug that people edit."""

    title: Title
    site: SiteName
    page: Slug
    description: LongText = ""
    severity: Severity = Severity.UNRATED
    source: BugSource = BugSource.UNKNOWN
    status: BugStatus = BugStatus.OPEN
    environments: Annotated[tuple[EnvironmentName, ...], Field(max_length=3)] = ()
    steps_to_reproduce: LongText = ""
    expected: LongText = ""
    actual: LongText = ""
    requirements: Annotated[tuple[Identifier, ...], Field(max_length=20)] = ()
    test_cases: Annotated[tuple[Identifier, ...], Field(max_length=20)] = ()
    archived: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class BugFilter:
    """The filters of the list of bugs."""

    search: SearchText = ""
    site: SiteName | None = None
    page_name: Slug | None = None
    severity: Severity | None = None
    source: BugSource | None = None
    status: BugStatus | None = None
    test_case: Identifier | None = None
    archived: bool = False
    page: Annotated[int, Field(ge=1, le=1000)] = 1

    def as_search(self) -> RecordSearch:
        """Return the filters in the form that storage uses."""
        chosen = {
            "site": self.site,
            "page": self.page_name,
            "severity": self.severity,
            "source": self.source,
            "status": self.status,
            "test_cases": [self.test_case] if self.test_case else None,
            "archived": self.archived,
        }
        return RecordSearch(
            match={name: value for name, value in chosen.items() if value is not None},
            text=self.search,
            page=self.page,
        )
