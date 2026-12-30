"""Figures of the dashboard."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class DashboardFigures:
    """The first figures of the dashboard, as it shows them."""

    cases: str
    automated: str
    open_bugs: str
