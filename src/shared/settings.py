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
_SAFE_NAME = re.compile(r"[a-z][a-z0-9_-]*")


class ConfigurationError(Exception):
    """A site, environment or suite is missing or badly configured."""


class Settings:
    """Reads and checks one configuration folder."""

    def __init__(self, root: Path = CONFIG_ROOT) -> None:
        self._root = root

    def environment(self, site: str, name: str) -> Environment:
        """Load one environment, for example ``toolshop`` and ``staging``.

        Raises:
            ConfigurationError: If the environment does not exist or is invalid.
        """
        path = self._root / Folder.SITES / site / FileName.ENVIRONMENT.format(name=name)
        names_are_safe = _SAFE_NAME.fullmatch(site) and _SAFE_NAME.fullmatch(name)
        if not names_are_safe or not path.is_file():
            msg = ConfigMessage.UNKNOWN_ENVIRONMENT.format(site=site, name=name)
            raise ConfigurationError(msg)
        content = self._read(path)
        if not isinstance(content, dict):
            msg = ConfigMessage.NOT_A_MAPPING.format(path=path)
            raise ConfigurationError(msg)
        values = {**content, "site": site, "name": name}
        return self._validate(TypeAdapter(Environment), values, path)

    def sites(self) -> list[str]:
        """Return the names of all configured sites."""
        folders = (self._root / Folder.SITES).iterdir()
        return sorted(path.name for path in folders if path.is_dir())

    def environments(self, site: str) -> list[Environment]:
        """Return every environment of a site, including unavailable ones."""
        return [self.environment(site, name) for name in EnvironmentName]

    def suites(self) -> dict[str, Suite]:
        """Return the suites that may be run, by name."""
        path = self._root / FileName.SUITES
        return self._validate(TypeAdapter(dict[str, Suite]), self._read(path), path)

    @staticmethod
    def _read(path: Path) -> object:
        try:
            return yaml.safe_load(path.read_text(encoding=ENCODING))
        except yaml.YAMLError as error:
            msg = ConfigMessage.NOT_YAML.format(path=path, error=error)
            raise ConfigurationError(msg) from error

    @staticmethod
    def _validate[Shape](shape: TypeAdapter[Shape], data: object, path: Path) -> Shape:
        try:
            return shape.validate_python(data)
        except ValidationError as error:
            msg = ConfigMessage.INVALID.format(path=path, error=error)
            raise ConfigurationError(msg) from error
