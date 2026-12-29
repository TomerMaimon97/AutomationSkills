"""Short forms of records, so that a list does not fill an agent's memory."""

from dataclasses import dataclass

from resources.names import SiteName
from test_runner.server.types.bugs_page import BugStatus, Severity
from test_runner.server.types.cases_page import CaseStatus, Level


@dataclass(frozen=True, slots=True, kw_only=True)
class CaseItem:
    """A test case in a list."""

    id: str
    title: str
    site: SiteName
    page: str
    level: Level
    status: CaseStatus
    is_automated: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class BugItem:
    """A bug in a list."""

    id: str
    title: str
    site: SiteName
    page: str
    severity: Severity
    status: BugStatus
    test_cases: tuple[str, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class ItemList[Item]:
    """One page of a list."""

    items: tuple[Item, ...]
    total: int
    page: int
    page_size: int
