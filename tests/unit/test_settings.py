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
from utilities.verifications.verify import Verify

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
    """A valid settings file is read with its site, status, address and features."""
    environment = Settings(root).environment(SHOP.site, SHOP.name)

    Verify.value((environment.site, environment.name)).equals((SHOP.site, SHOP.name))
    Verify.value(environment.availability).equals(Availability.EXISTS)
    Verify.value(environment.api_url).equals(SHOP_API_URL)
    Verify.value(environment.features).equals(SHOP.features)


@pytest.mark.parametrize(("site", "name"), UNKNOWN_ENVIRONMENTS)
def test_rejects_unknown_or_unsafe_names(root: Path, site: str, name: str) -> None:
    """A site or environment name that is unknown or unsafe is refused."""
    message = ConfigMessage.UNKNOWN_ENVIRONMENT.format(site=site, name=name)

    with pytest.raises(ConfigurationError, match=re.escape(message)):
        Settings(root).environment(site, name)


@pytest.mark.parametrize("change", INVALID_CHANGES, ids=str)
def test_reports_the_field_that_is_wrong(root: Path, change: Change) -> None:
    """A wrong value is reported with the name of its field."""
    config = yaml.safe_load(SHOP_FILE.read_text(encoding=ENCODING))
    write_environment(root, yaml.safe_dump({**config, change.field: change.value}))

    with pytest.raises(ConfigurationError, match=change.field):
        Settings(root).environment(SHOP.site, SHOP.name)


def test_unavailable_environment_needs_no_url(tmp_path: Path) -> None:
    """An environment that does not exist needs no address, and nothing can run on it."""
    config = {"label": SHOP.label, "availability": Availability.UNAVAILABLE.value}
    write_environment(tmp_path, yaml.safe_dump(config), EnvironmentName.STAGING)

    environment = Settings(tmp_path).environment(SHOP.site, EnvironmentName.STAGING)

    Verify.value(environment.ui_url).equals(None)
    Verify.value(environment.runnable).equals(False)


def test_every_known_site_is_configured() -> None:
    """Every site in the code has settings, and there are no settings for other sites."""
    Verify.value(set(COMMITTED.sites())).equals(set(SiteName))


def test_every_committed_site_shows_all_three_environments() -> None:
    """Every site describes staging, preprod and prod, also those that it does not have."""
    for site in COMMITTED.sites():
        names = [environment.name for environment in COMMITTED.environments(site)]
        Verify.value(names).equals(list(EnvironmentName))


def test_committed_environments_only_use_known_suites() -> None:
    """No environment offers a suite that does not exist."""
    known = set(COMMITTED.suites())
    for site in COMMITTED.sites():
        for environment in COMMITTED.environments(site):
            Verify.value(environment.suites - known).equals(set())


def test_load_tests_are_only_allowed_on_a_private_copy() -> None:
    """Of all real environments, only the private Toolshop copy allows load tests."""
    allowed = {
        (site, environment.name)
        for site in COMMITTED.sites()
        for environment in COMMITTED.environments(site)
        if environment.allows_load or SuiteName.LOAD in environment.suites
    }
    Verify.value(allowed).equals({(SiteName.TOOLSHOP, EnvironmentName.PREPROD)})
