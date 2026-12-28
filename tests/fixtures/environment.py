"""Pytest plugin that selects the site and environment under test."""

from pathlib import Path

import pytest

from src.shared.policy import skip_reason, too_many_workers
from src.shared.settings import ConfigurationError, Environment, load_environment
from utilities.allure_report import write_environment

ENVIRONMENT = pytest.StashKey[Environment]()


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add the options that choose what to test."""
    group = parser.getgroup("automation")
    group.addoption("--site", default="toolshop", help="Site under test (default: toolshop)")
    group.addoption("--env", default="prod", help="staging, preprod or prod (default: prod)")


def pytest_configure(config: pytest.Config) -> None:
    """Load the chosen environment, and stop early if it is wrong."""
    try:
        environment = load_environment(config.getoption("--site"), config.getoption("--env"))
    except ConfigurationError as error:
        raise pytest.UsageError(str(error)) from error
    problem = too_many_workers(environment, config.getoption("numprocesses", None))
    if problem is not None:
        raise pytest.UsageError(problem)
    config.stash[ENVIRONMENT] = environment


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip tests that must not run on the chosen environment."""
    environment = config.stash[ENVIRONMENT]
    for item in items:
        if "unit" in item.path.relative_to(config.rootpath).parts:
            continue
        features = {
            str(name) for mark in item.iter_markers("requires_feature") for name in mark.args
        }
        prod_safe = item.get_closest_marker("prod_safe") is not None
        reason = skip_reason(environment, features, prod_safe=prod_safe)
        if reason is not None:
            item.add_marker(pytest.mark.skip(reason=reason))


def pytest_report_header(config: pytest.Config) -> str:
    """Show the target at the top of the test output."""
    environment = config.stash[ENVIRONMENT]
    return f"target: {environment.site}/{environment.name} ({environment.label})"


@pytest.fixture(scope="session")
def environment(pytestconfig: pytest.Config) -> Environment:
    """Return the environment under test."""
    return pytestconfig.stash[ENVIRONMENT]


@pytest.fixture(scope="session")
def base_url(environment: Environment) -> str | None:
    """Point Playwright's relative URLs at the chosen environment."""
    return environment.ui_url


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Record the target in the Allure results, once per run."""
    results = session.config.getoption("allure_report_dir", None)
    is_worker = hasattr(session.config, "workerinput")
    if results and not is_worker:
        write_environment(Path(results), session.config.stash[ENVIRONMENT])
