"""Typed settings for the sites, environments and suites under ``config/``."""

import re
from pathlib import Path

import yaml
from pydantic import TypeAdapter, ValidationError

from resources.messages import ConfigMessage
from resources.names import ENCODING, EnvironmentName, FileName, Folder
from src.shared.types.environment import Environment
from src.shared.types.suite import Suite

CONFIG_ROOT = Path(__file__).resolve().parents[2] / Folder.CONFIG
_SAFE_NAME = re.compile(r"[a-z][a-z0-9-]*")


class ConfigurationError(Exception):
    """A site, environment or suite is missing or badly configured."""


def _read_yaml(path: Path) -> object:
    try:
        return yaml.safe_load(path.read_text(encoding=ENCODING))
    except yaml.YAMLError as error:
        msg = ConfigMessage.NOT_YAML.format(path=path, error=error)
        raise ConfigurationError(msg) from error


def load_environment(site: str, name: str, root: Path = CONFIG_ROOT) -> Environment:
    """Load one environment, for example ``toolshop`` and ``staging``.

    Raises:
        ConfigurationError: If the environment does not exist or is invalid.
    """
    path = root / Folder.SITES / site / FileName.ENVIRONMENT.format(name=name)
    names_are_safe = _SAFE_NAME.fullmatch(site) and _SAFE_NAME.fullmatch(name)
    if not names_are_safe or not path.is_file():
        msg = ConfigMessage.UNKNOWN_ENVIRONMENT.format(site=site, name=name)
        raise ConfigurationError(msg)
    content = _read_yaml(path)
    if not isinstance(content, dict):
        msg = ConfigMessage.NOT_A_MAPPING.format(path=path)
        raise ConfigurationError(msg)
    try:
        return TypeAdapter(Environment).validate_python({**content, "site": site, "name": name})
    except ValidationError as error:
        msg = ConfigMessage.INVALID.format(path=path, error=error)
        raise ConfigurationError(msg) from error


def list_sites(root: Path = CONFIG_ROOT) -> list[str]:
    """Return the names of all configured sites."""
    return sorted(path.name for path in (root / Folder.SITES).iterdir() if path.is_dir())


def list_environments(site: str, root: Path = CONFIG_ROOT) -> list[Environment]:
    """Return every environment of a site, including unavailable ones."""
    return [load_environment(site, name, root) for name in EnvironmentName]


def load_suites(root: Path = CONFIG_ROOT) -> dict[str, Suite]:
    """Return the suites that may be run, by name."""
    path = root / FileName.SUITES
    try:
        return TypeAdapter(dict[str, Suite]).validate_python(_read_yaml(path))
    except ValidationError as error:
        msg = ConfigMessage.INVALID.format(path=path, error=error)
        raise ConfigurationError(msg) from error
