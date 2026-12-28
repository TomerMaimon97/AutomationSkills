"""Test cases."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from pydantic import ConfigDict, Field, with_config

from resources.names import EnvironmentName, SiteName
from test_runner.server.types.record import RecordSearch
from test_runner.server.types.text import Identifier, LongText, SearchText, Slug, Title


class Level(StrEnum):
    """How a case is tested."""

    API = "api"
    CONTRACT = "contract"
    UI = "ui"
    E2E = "e2e"
    ACCESSIBILITY = "accessibility"
    LOAD = "load"


class Priority(StrEnum):
    """How much a case matters."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class CaseStatus(StrEnum):
    """Whether a case is complete."""

    DRAFT = "draft"
    READY = "ready"


class Plan(StrEnum):
    """What we intend for automation. Whether it is automated follows from its linked test."""

    NONE = "none"
    PLANNED = "planned"
    NOT_WORTH_IT = "not_worth_it"


class Automation(StrEnum):
    """Choices of the automation filter."""

    AUTOMATED = "automated"
    NOT_AUTOMATED = "not_automated"


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class CaseStep:
    """One step, and what should happen."""

    action: LongText
    expected: LongText


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class CaseContent:
    """The part of a test case that people edit."""

    title: Title
    site: SiteName
    page: Slug
    level: Level
    description: LongText = ""
    environments: Annotated[tuple[EnvironmentName, ...], Field(max_length=3)] = ()
    tags: Annotated[tuple[Slug, ...], Field(max_length=20)] = ()
    priority: Priority = Priority.MEDIUM
    requirements: Annotated[tuple[Identifier, ...], Field(max_length=20)] = ()
    preconditions: LongText = ""
    test_data: LongText = ""
    steps: Annotated[tuple[CaseStep, ...], Field(max_length=50)] = ()
    status: CaseStatus = CaseStatus.DRAFT
    automation_plan: Plan = Plan.NONE
    archived: bool = False


@dataclass(frozen=True, slots=True, kw_only=True)
class CaseFilter:
    """The filters of the list of test cases."""

    search: SearchText = ""
    site: SiteName | None = None
    page_name: Slug | None = None
    level: Level | None = None
    tag: Slug | None = None
    status: CaseStatus | None = None
    automation: Automation | None = None
    archived: bool = False
    page: Annotated[int, Field(ge=1, le=1000)] = 1

    def as_search(self) -> RecordSearch:
        """Return the filters in the form that storage uses."""
        chosen = {
            "site": self.site,
            "page": self.page_name,
            "level": self.level,
            "status": self.status,
            "tags": [self.tag] if self.tag else None,
            "archived": self.archived,
        }
        automated = None if self.automation is None else self.automation is Automation.AUTOMATED
        return RecordSearch(
            match={name: value for name, value in chosen.items() if value is not None},
            text=self.search,
            automated=automated,
            page=self.page,
        )
