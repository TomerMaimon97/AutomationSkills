"""Pytest plugin that selects the site and environment under test."""

from pathlib import Path

import pytest

from resources.messages import OptionHelp, SelectionMessage
from resources.names import (
    BROWSER_TESTS,
    SITE_MANAGERS,
    EnvironmentName,
    Fixture,
    Folder,
    Marker,
    Option,
    SiteName,
)
from src.scripts.case_scanner import CaseScanner
from src.shared.policy import RunPolicy
from src.shared.run_selection import RunSelection
from src.shared.settings import ConfigurationError, Settings
from src.shared.source_version import SourceVersion
from src.shared.types.environment import Availability, Environment
from src.shared.types.load import LoadPlan
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.locust_utils.locust_runner import LoadRunner
from utilities.integrations.zap_utils.zap_scanner import ZapScanner

ENVIRONMENT = pytest.StashKey[Environment]()
LOAD_PLAN = pytest.StashKey[LoadPlan | None]()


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
    group.addoption(Option.SUITE, help=OptionHelp.SUITE)
    group.addoption(Option.TEST_CASE, action="append", default=[], help=OptionHelp.TEST_CASE)
    group.addoption(Option.RETRIES, type=int, default=0, help=OptionHelp.RETRIES)
    group.addoption(Option.USERS, type=int, help=OptionHelp.USERS)
    group.addoption(Option.SPAWN_RATE, type=int, help=OptionHelp.SPAWN_RATE)
    group.addoption(Option.RUN_TIME, type=int, help=OptionHelp.RUN_TIME)


def choose_tests(config: pytest.Config, environment: Environment) -> None:
    """Point pytest at the tests of the chosen suite or test cases.

    Parallel workers read the command again, so each of them does the same.
    """
    selection = RunSelection(environment, config.rootpath)
    config.option.reruns = selection.retries(config.getoption(Option.RETRIES))
    name, case_ids = config.getoption(Option.SUITE), config.getoption(Option.TEST_CASE)
    has_paths = config.args_source is pytest.Config.ArgsSource.ARGS
    if [has_paths, bool(name), bool(case_ids)].count(True) > 1:
        raise ValueError(SelectionMessage.ONE_CHOICE)
    if name:
        suite = selection.suite(name, Settings().suites())
        config.args = [str(config.rootpath / path) for path in suite.paths]
        config.option.markexpr = selection.markers(suite, config.option.markexpr)
    elif case_ids:
        tests = selection.test_cases(case_ids, CaseScanner().tests())
        config.args = [str(config.rootpath / test) for test in tests]


def pytest_configure(config: pytest.Config) -> None:
    """Load the chosen environment, and stop early if it is wrong."""
    try:
        environment = Settings().environment(
            config.getoption(Option.SITE), config.getoption(Option.ENVIRONMENT)
        )
        config.stash[LOAD_PLAN] = RunPolicy(environment).load_plan(
            users=config.getoption(Option.USERS),
            spawn_rate=config.getoption(Option.SPAWN_RATE),
            seconds=config.getoption(Option.RUN_TIME),
        )
        choose_tests(config, environment)
    except (ConfigurationError, ValueError) as error:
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


@pytest.hookimpl(tryfirst=True)
def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    """Run browser tests once per chosen browser, and name the browser in their results.

    A manager opens the browser only when it is used, so pytest-playwright cannot see that these
    tests need one. It does the rest once the name is there.
    """
    names = metafunc.fixturenames
    folders = metafunc.definition.path.relative_to(metafunc.config.rootpath).parts
    uses_browser = not (SITE_MANAGERS.isdisjoint(names) or BROWSER_TESTS.isdisjoint(folders))
    if uses_browser and Fixture.BROWSER_NAME not in names:
        names.append(Fixture.BROWSER_NAME)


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
        if load:
            # The result of a load test comes from one run, so it is never repeated.
            # Parallel workers can only be sent plain text, not the enum itself.
            item.add_marker(getattr(pytest.mark, Marker.RETRIES.value)(reruns=0))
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
def load_runner(environment: Environment, pytestconfig: pytest.Config) -> LoadRunner:
    """Run load scenarios against the chosen environment, with the chosen load."""
    return LoadRunner(environment, pytestconfig.stash[LOAD_PLAN])


@pytest.fixture
def zap_scanner(environment: Environment) -> ZapScanner:
    """Scan the chosen private copy with OWASP ZAP. It runs only where the image is present."""
    return ZapScanner(environment)


def pytest_sessionfinish(session: pytest.Session) -> None:
    """Record the target in the Allure results, once per run."""
    results = session.config.getoption(Option.ALLURE_RESULTS, None)
    is_worker = hasattr(session.config, Option.WORKER_INPUT)
    if results and not is_worker:
        AllureReport().write_environment(
            Path(results), session.config.stash[ENVIRONMENT], SourceVersion().current()
        )
