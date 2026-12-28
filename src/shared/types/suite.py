"""A set of tests that may be run."""

from dataclasses import dataclass

from pydantic import ConfigDict, with_config


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class Suite:
    """A named set of tests that the executor is allowed to run."""

    description: str
    paths: tuple[str, ...]
    markers: str = ""
