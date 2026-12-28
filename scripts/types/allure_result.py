"""The parts of an Allure result file that we use."""

from dataclasses import dataclass
from typing import Annotated

from pydantic import Field


@dataclass(frozen=True, slots=True, kw_only=True)
class AllureDetails:
    """Why a test did not pass."""

    message: str = ""


@dataclass(frozen=True, slots=True, kw_only=True)
class AllureParameter:
    """One value that a test was run with."""

    name: str
    value: str


@dataclass(frozen=True, slots=True, kw_only=True)
class AllureStep:
    """One step of a test."""

    name: str
    status: str = ""


@dataclass(frozen=True, slots=True, kw_only=True)
class AllureResult:
    """How one test ended. Times are in milliseconds since 1970."""

    name: Annotated[str, Field(validation_alias="fullName")]
    status: str
    start: int
    stop: int
    details: Annotated[AllureDetails, Field(validation_alias="statusDetails")] = AllureDetails()
    parameters: tuple[AllureParameter, ...] = ()
    steps: tuple[AllureStep, ...] = ()
