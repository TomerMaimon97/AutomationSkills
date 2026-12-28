"""An environment of a site under test."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import AfterValidator, ConfigDict, Field, HttpUrl, with_config

from resources.messages import ConfigMessage
from resources.names import LOCAL_HOSTS
from src.shared.types.load import LoadLimits


class Availability(StrEnum):
    """Whether an environment really exists."""

    EXISTS = "exists"
    STAND_IN = "stand_in"
    PRIVATE = "private"
    UNAVAILABLE = "unavailable"


def _check_url(value: str) -> str:
    """Validate a URL but keep it as text, without a trailing slash."""
    HttpUrl(value)
    return value.rstrip("/")


Url = Annotated[str, AfterValidator(_check_url)]


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class Environment:
    """One environment of a site under test."""

    site: str
    name: str
    label: str
    availability: Availability
    ui_url: Url | None = None
    api_url: Url | None = None
    features: frozenset[str] = frozenset()
    suites: frozenset[str] = frozenset()
    max_workers: Annotated[int, Field(ge=1, le=16)] = 1
    prod_safe_only: bool = False
    load: LoadLimits | None = None

    def __post_init__(self) -> None:
        if self.runnable and self.ui_url is None:
            raise ValueError(ConfigMessage.UI_URL_REQUIRED)
        if self.allows_load and self.availability is not Availability.PRIVATE:
            raise ValueError(ConfigMessage.LOAD_IS_PRIVATE)
        if self.availability is Availability.PRIVATE:
            for url in (self.ui_url, self.api_url):
                if url is not None and urlsplit(url).hostname not in LOCAL_HOSTS:
                    raise ValueError(ConfigMessage.PRIVATE_IS_LOCAL.format(url=url))

    @property
    def runnable(self) -> bool:
        """Whether tests may target this environment at all."""
        return self.availability is not Availability.UNAVAILABLE

    @property
    def allows_load(self) -> bool:
        """Whether load tests may run here."""
        return self.load is not None
