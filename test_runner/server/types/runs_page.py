"""Finished test runs and their results."""

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Final

from pydantic import AwareDatetime, ConfigDict, Field, StringConstraints, with_config

from resources.names import EnvironmentName, SiteName
from test_runner.server.types.text import Identifier, LongText, ShortText

# Outside these years a time could be stored and then not be read again.
_FIRST: Final = datetime(2020, 1, 1, tzinfo=UTC)
_LAST: Final = datetime(2100, 1, 1, tzinfo=UTC)
_DAY: Final = 86_400_000

Moment = Annotated[AwareDatetime, Field(ge=_FIRST, le=_LAST)]
# A Git commit. "-dirty" means that the code had changes which were not committed.
Commit = Annotated[str, StringConstraints(pattern=r"^([0-9a-f]{40}(-dirty)?)?$")]
TestName = Annotated[
    str, StringConstraints(max_length=300, pattern=r"^tests/[A-Za-z0-9_/]+\.py::[A-Za-z0-9_:]+$")
]


class ResultStatus(StrEnum):
    """How a test ended. The order is the order on the page."""

    FAILED = "failed"
    BROKEN = "broken"
    KNOWN_DEFECT = "known_defect"
    SKIPPED = "skipped"
    PASSED = "passed"


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class ResultStep:
    """One step of a test."""

    name: ShortText
    status: ResultStatus


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class RunResult:
    """How one test ended, and why."""

    test: TestName
    status: ResultStatus
    duration_ms: Annotated[int, Field(ge=0, le=_DAY)]
    parameters: ShortText = ""
    case_id: Identifier | None = None
    bug_id: Identifier | None = None
    message: LongText = ""
    steps: Annotated[tuple[ResultStep, ...], Field(max_length=200)] = ()


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class RunContent:
    """A finished run, as it is sent."""

    site: SiteName
    environment: EnvironmentName
    started_at: Moment
    finished_at: Moment
    results: Annotated[tuple[RunResult, ...], Field(min_length=1, max_length=2000)]
    commit: Commit = ""


@dataclass(frozen=True, slots=True, kw_only=True)
class RunSummary:
    """A stored run, with the number of results of each status."""

    id: int
    site: SiteName
    environment: EnvironmentName
    commit: str
    started_at: datetime
    finished_at: datetime
    counts: dict[ResultStatus, int]


@dataclass(frozen=True, slots=True, kw_only=True)
class Run(RunSummary):
    """A stored run with its results, failures first."""

    results: tuple[RunResult, ...]


@dataclass(frozen=True, slots=True, kw_only=True)
class RunList:
    """One page of the list of runs, newest first."""

    items: tuple[RunSummary, ...]
    total: int
    page: int
    page_size: int


@dataclass(frozen=True, slots=True, kw_only=True)
class RunFilter:
    """The filters of the list of runs."""

    site: SiteName | None = None
    environment: EnvironmentName | None = None
    page: Annotated[int, Field(ge=1, le=1000)] = 1


@dataclass(frozen=True, slots=True, kw_only=True)
class CaseResult:
    """How the test of one case ended in one run."""

    run: RunSummary
    status: ResultStatus
    duration_ms: int
    message: str = ""
