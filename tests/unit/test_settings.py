"""Tests for loading site environments from YAML."""

from pathlib import Path

import pytest

from src.shared.settings import (
    Availability,
    ConfigurationError,
    list_environments,
    list_sites,
    load_environment,
    load_suites,
)

VALID = """
label: "Exists: live public site"
availability: exists
ui_url: https://shop.example
api_url: https://api.shop.example
features: [products]
suites: [smoke]
max_workers: 2
"""


def write_environment(root: Path, text: str, name: str = "prod") -> None:
    """Write one environment file for the made-up site 'shop'."""
    folder = root / "sites" / "shop"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.yaml").write_text(text, encoding="utf-8")


def test_loads_a_valid_environment(tmp_path: Path) -> None:
    write_environment(tmp_path, VALID)

    environment = load_environment("shop", "prod", tmp_path)

    assert (environment.site, environment.name) == ("shop", "prod")
    assert environment.availability is Availability.EXISTS
    assert environment.api_url == "https://api.shop.example"
    assert environment.features == {"products"}


@pytest.mark.parametrize(
    ("site", "name"),
    [("shop", "missing"), ("../shop", "prod"), ("shop", "../../secret"), ("SHOP", "prod")],
)
def test_rejects_unknown_or_unsafe_names(tmp_path: Path, site: str, name: str) -> None:
    write_environment(tmp_path, VALID)

    with pytest.raises(ConfigurationError, match="Unknown environment"):
        load_environment(site, name, tmp_path)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (("max_workers: 2", "max_workers: 0"), "max_workers"),
        (("max_workers: 2", "max_wrokers: 2"), "max_wrokers"),
        (("ui_url: https://shop.example", ""), "ui_url"),
        (("ui_url: https://shop.example", "ui_url: not-a-url"), "ui_url"),
    ],
)
def test_reports_the_field_that_is_wrong(
    tmp_path: Path, change: tuple[str, str], message: str
) -> None:
    write_environment(tmp_path, VALID.replace(*change))

    with pytest.raises(ConfigurationError, match=message):
        load_environment("shop", "prod", tmp_path)


def test_unavailable_environment_needs_no_url(tmp_path: Path) -> None:
    write_environment(tmp_path, "label: Not available\navailability: unavailable\n", "staging")

    environment = load_environment("shop", "staging", tmp_path)

    assert environment.ui_url is None
    assert not environment.runnable


def test_every_committed_site_shows_all_three_environments() -> None:
    for site in list_sites():
        names = [environment.name for environment in list_environments(site)]
        assert names == ["staging", "preprod", "prod"]


def test_committed_environments_only_use_known_suites() -> None:
    known = set(load_suites())
    for site in list_sites():
        for environment in list_environments(site):
            assert environment.suites <= known


def test_load_tests_are_only_allowed_on_a_private_copy() -> None:
    allowed = {
        (site, environment.name)
        for site in list_sites()
        for environment in list_environments(site)
        if environment.allows_load or "load" in environment.suites
    }
    assert allowed == {("toolshop", "preprod")}
