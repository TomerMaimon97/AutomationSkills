"""Pytest plugin that selects the site and environment under test."""

from pathlib import Path

import pytest

from resources.messages import OptionHelp
from resources.names import EnvironmentName, Folder, Marker, Option, SiteName
from src.shared.policy import RunPolicy
from src.shared.settings import ConfigurationError, Settings
from src.shared.source_version import SourceVersion
from src.shared.types.environment import Availability, Environment
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.locust_utils.locust_runner import LoadRunner

ENVIRONMENT = pytest.StashKey[Environment]()


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add the options that choose what to test."""
    group = parser.getgroup(Option.GROUP)
    site, environment = SiteName.TOOLSHOP, EnvironmentName.PROD
    group.addoption(Option.SITE, default=site, help=OptionHelp.SITE.format(default=site))
    group.addoption(
        Option.ENVIRONMENT,
        default=environment,
        help=OptionHelp.ENVIRONMENT.format(default=environment),
    )


def pytest_configure(config: pytest.Config) -> None:
    """Load the chosen environment, and stop early if it is wrong."""
    try:
        environment = Settings().environment(
            config.getoption(Option.SITE), config.getoption(Option.ENVIRONMENT)
        )
    except ConfigurationError as error:
        raise pytest.UsageError(str(error)) from error
    problem = RunPolicy(environment).too_many_workers(config.getoption(Option.WORKERS, None))
    if problem is not None:
        raise pytest.UsageError(problem)
    config.stash[ENVIRONMENT] = environment
    # Set even when --base-url was given, so the target always matches the guards.
    config.option.base_url = environment.ui_url


def pytest_ignore_collect(collection_path: Path, config: pytest.Config) -> bool | None:
    """Leave out the folders that hold another site's tests."""
    site = config.stash[ENVIRONMENT].site
    is_other_site = collection_path.is_dir() and collection_path.name in set(SiteName) - {site}
    return True if is_other_site else None


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip tests that must not run on the chosen environment."""
    policy = RunPolicy(config.stash[ENVIRONMENT])
    for item in items:
        if Folder.UNIT_TESTS in item.path.relative_to(config.rootpath).parts:
            continue
        features = {
            str(name) for mark in item.iter_markers(Marker.REQUIRES_FEATURE) for name in mark.args
        }
        prod_safe = item.get_closest_marker(Marker.PROD_SAFE) is not None
        intrusive = item.get_closest_marker(Marker.INTRUSIVE) is not None
        load = item.get_closest_marker(Marker.LOAD) is not None
        private_only = item.get_closest_marker(Marker.PRIVATE_ONLY) is not None
        reason = policy.skip_reason(
            features,
            prod_safe=prod_safe,
            intrusive=intrusive,
            load=load,
            private_only=private_only,
        )
        if reason is not None:
            item.add_marker(pytest.mark.skip(reason=reason))


def pytest_report_header(config: pytest.Config) -> str:
    """Show the target at the top of the test output."""
    environment = config.stash[ENVIRONMENT]
    return OptionHelp.HEADER.format(
        site=environment.site, name=environment.name, label=environment.label
    )


@pytest.fixture(scope="session")
def environment(pytestconfig: pytest.Config) -> Environment:
    """Return the environment under test."""
    return pytestconfig.stash[ENVIRONMENT]


@pytest.fixture(scope="session")
def on_private_copy(environment: Environment) -> bool:
    """Return whether the site is the private copy, for defects that only its version has."""
    return environment.availability is Availability.PRIVATE


@pytest.fixture
def load_runner(environment: Environment) -> LoadRunner:
    """Run load scenarios against the chosen environment."""
    return LoadRunner(environment)


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Record the target in the Allure results, once per run."""
    results = session.config.getoption(Option.ALLURE_RESULTS, None)
    is_worker = hasattr(session.config, Option.WORKER_INPUT)
    if results and not is_worker:
        AllureReport().write_environment(
            Path(results), session.config.stash[ENVIRONMENT], SourceVersion().current()
        )
