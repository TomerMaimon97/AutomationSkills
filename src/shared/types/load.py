"""How much load an environment takes."""

from dataclasses import dataclass
from typing import Annotated

from pydantic import ConfigDict, Field, with_config

Count = Annotated[int, Field(ge=1)]


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class LoadLimits:
    """The usual load of an environment, and the most that it allows."""

    users: Count
    seconds: Count
    max_users: Count
    max_seconds: Count


@dataclass(frozen=True, slots=True, kw_only=True)
class LoadPlan:
    """The load of one run. The spawn rate is how many users arrive per second."""

    users: int
    spawn_rate: int
    seconds: int
