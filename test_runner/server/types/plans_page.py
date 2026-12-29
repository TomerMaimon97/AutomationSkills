"""Test plans: rules that choose test cases."""

from dataclasses import dataclass

from pydantic import ConfigDict, with_config

from resources.names import SiteName


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class PlanRule:
    """A plan as plans.json describes it. A case that fits any of the lists is part of it."""

    id: str
    name: str
    goal: str
    sites: tuple[str, ...] = ()
    # Pages of the tested shops. Test Runner has pages with the same names.
    shop_pages: tuple[str, ...] = ()
    levels: tuple[str, ...] = ()
    tags: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True, kw_only=True)
class PlannedCase:
    """What decides whether a case is part of a plan."""

    id: str
    site: SiteName
    page: str
    level: str
    tags: tuple[str, ...]
    is_automated: bool


@dataclass(frozen=True, slots=True, kw_only=True)
class PlanSummary:
    """A plan with its cases."""

    id: str
    name: str
    goal: str
    automated: int
    cases: tuple[str, ...]
    not_automated: tuple[str, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class Gap:
    """A requirement without an automated test, and the cases that describe it."""

    requirement: str
    cases: tuple[str, ...]
