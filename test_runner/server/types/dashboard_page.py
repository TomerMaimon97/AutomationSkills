"""The numbers of the dashboard."""

from dataclasses import dataclass

from resources.names import SiteName


@dataclass(frozen=True, slots=True, kw_only=True)
class PageSummary:
    """What is known about one page of a tested site, without anything archived."""

    site: SiteName
    page: str
    cases: int
    automated: int
    open_bugs: int
