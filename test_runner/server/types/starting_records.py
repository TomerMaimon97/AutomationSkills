"""The records that a new database starts with."""

from dataclasses import dataclass

from pydantic import ConfigDict, with_config

from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent
from test_runner.server.types.text import Identifier


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class StartingRecords:
    """Test cases and bugs, by ID."""

    cases: dict[Identifier, CaseContent]
    bugs: dict[Identifier, BugContent]
