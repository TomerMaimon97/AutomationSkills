"""Tests for loading site environments from YAML."""

import re
from pathlib import Path

import pytest
import yaml

from resources.messages import ConfigMessage
from resources.names import ENCODING, EnvironmentName, FileName, Folder, SiteName, SuiteName
from resources.test_data.shop import (
    INVALID_CHANGES,
    SHOP,
    SHOP_API_URL,
    SHOP_FILE,
    UNKNOWN_ENVIRONMENTS,
)
from resources.types.change import Change
from src.shared.settings import ConfigurationError, Settings
from src.shared.types.environment import Availability

COMMITTED = Settings()


def write_environment(root: Path, text: str, name: str = SHOP.name) -> None:
    """Write one environment file for the made-up shop."""
    folder = root / Folder.SITES / SHOP.site
    folder.mkdir(parents=True, exist_ok=True)
    (folder / FileName.ENVIRONMENT.format(name=name)).write_text(text, encoding=ENCODING)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Return a configuration folder that holds the valid shop."""
    write_environment(tmp_path, SHOP_FILE.read_text(encoding=ENCODING))
    return tmp_path


def test_loads_a_valid_environment(root: Path) -> None:
    environment = Settings(root).environment(SHOP.site, SHOP.name)

    assert (environment.site, environment.name) == (SHOP.site, SHOP.name)
    assert environment.availability is Availability.EXISTS
    assert environment.api_url == SHOP_API_URL
    assert environment.features == SHOP.features


@pytest.mark.parametrize(("site", "name"), UNKNOWN_ENVIRONMENTS)
def test_rejects_unknown_or_unsafe_names(root: Path, site: str, name: str) -> None:
    message = ConfigMessage.UNKNOWN_ENVIRONMENT.format(site=site, name=name)

    with pytest.raises(ConfigurationError, match=re.escape(message)):
        Settings(root).environment(site, name)


@pytest.mark.parametrize("change", INVALID_CHANGES, ids=str)
def test_reports_the_field_that_is_wrong(root: Path, change: Change) -> None:
    config = yaml.safe_load(SHOP_FILE.read_text(encoding=ENCODING))
    write_environment(root, yaml.safe_dump({**config, change.field: change.value}))

    with pytest.raises(ConfigurationError, match=change.field):
        Settings(root).environment(SHOP.site, SHOP.name)


def test_unavailable_environment_needs_no_url(tmp_path: Path) -> None:
    config = {"label": SHOP.label, "availability": Availability.UNAVAILABLE.value}
    write_environment(tmp_path, yaml.safe_dump(config), EnvironmentName.STAGING)

    environment = Settings(tmp_path).environment(SHOP.site, EnvironmentName.STAGING)

    assert environment.ui_url is None
    assert not environment.runnable


def test_every_known_site_is_configured() -> None:
    assert set(COMMITTED.sites()) == set(SiteName)


def test_every_committed_site_shows_all_three_environments() -> None:
    for site in COMMITTED.sites():
        names = [environment.name for environment in COMMITTED.environments(site)]
        assert names == list(EnvironmentName)


def test_committed_environments_only_use_known_suites() -> None:
    known = set(COMMITTED.suites())
    for site in COMMITTED.sites():
        for environment in COMMITTED.environments(site):
            assert environment.suites <= known


def test_load_tests_are_only_allowed_on_a_private_copy() -> None:
    allowed = {
        (site, environment.name)
        for site in COMMITTED.sites()
        for environment in COMMITTED.environments(site)
        if environment.allows_load or SuiteName.LOAD in environment.suites
    }
    assert allowed == {(SiteName.TOOLSHOP, EnvironmentName.PREPROD)}
