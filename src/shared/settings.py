"""Typed settings for the sites, environments and suites under ``config/``."""

import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import (
    AfterValidator,
    ConfigDict,
    Field,
    HttpUrl,
    TypeAdapter,
    ValidationError,
    with_config,
)

CONFIG_ROOT = Path(__file__).resolve().parents[2] / "config"
ENVIRONMENT_ORDER = ("staging", "preprod", "prod")
_SAFE_NAME = re.compile(r"[a-z][a-z0-9-]*")


class ConfigurationError(Exception):
    """A site, environment or suite is missing or badly configured."""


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
    allows_load: bool = False

    def __post_init__(self) -> None:
        if self.runnable and self.ui_url is None:
            msg = "ui_url is required unless the environment is unavailable"
            raise ValueError(msg)

    @property
    def runnable(self) -> bool:
        """Whether tests may target this environment at all."""
        return self.availability is not Availability.UNAVAILABLE


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class Suite:
    """A named set of tests that the executor is allowed to run."""

    description: str
    paths: tuple[str, ...]
    markers: str = ""


def _read_yaml(path: Path) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        msg = f"{path} is not valid YAML: {error}"
        raise ConfigurationError(msg) from error


def load_environment(site: str, name: str, root: Path = CONFIG_ROOT) -> Environment:
    """Load one environment, for example ``toolshop`` and ``staging``.

    Raises:
        ConfigurationError: If the environment does not exist or is invalid.
    """
    path = root / "sites" / site / f"{name}.yaml"
    names_are_safe = _SAFE_NAME.fullmatch(site) and _SAFE_NAME.fullmatch(name)
    if not names_are_safe or not path.is_file():
        msg = f"Unknown environment: {site}/{name}"
        raise ConfigurationError(msg)
    content = _read_yaml(path)
    if not isinstance(content, dict):
        msg = f"{path} must contain a mapping"
        raise ConfigurationError(msg)
    try:
        return TypeAdapter(Environment).validate_python({**content, "site": site, "name": name})
    except ValidationError as error:
        msg = f"{path} is invalid: {error}"
        raise ConfigurationError(msg) from error


def list_sites(root: Path = CONFIG_ROOT) -> list[str]:
    """Return the names of all configured sites."""
    return sorted(path.name for path in (root / "sites").iterdir() if path.is_dir())


def list_environments(site: str, root: Path = CONFIG_ROOT) -> list[Environment]:
    """Return every environment of a site, including unavailable ones."""
    return [load_environment(site, name, root) for name in ENVIRONMENT_ORDER]


def load_suites(root: Path = CONFIG_ROOT) -> dict[str, Suite]:
    """Return the suites that may be run, by name."""
    path = root / "suites.yaml"
    try:
        return TypeAdapter(dict[str, Suite]).validate_python(_read_yaml(path))
    except ValidationError as error:
        msg = f"{path} is invalid: {error}"
        raise ConfigurationError(msg) from error
