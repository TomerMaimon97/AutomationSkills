"""Tests that load can only reach a private copy, and that results add up."""

import re
import subprocess
import sys
from dataclasses import replace

import pytest

from resources.messages import ConfigMessage, PolicyMessage
from resources.names import EnvironmentName, Option, SiteName
from resources.test_data.load import ENTRIES, LIMITS, PUBLIC_VISIT, TOTAL, USUAL_LOAD
from resources.test_data.shop import LOCAL_URL, SHOP, SHOP_API_URL, SUPPORTED
from src.shared.policy import RunPolicy
from src.shared.settings import Settings
from src.shared.types.environment import Availability
from src.shared.types.load import LoadPlan
from utilities.integrations.locust_utils.locust_runner import ROOT, LoadRunner
from utilities.types.load import LoadResult
from utilities.verifications.verify import Verify


@pytest.mark.parametrize("name", [EnvironmentName.STAGING, EnvironmentName.PROD])
def test_public_environments_refuse_load(name: EnvironmentName) -> None:
    """A public site refuses load twice: when tests are chosen, and when the load starts."""
    environment = Settings().environment(SiteName.TOOLSHOP, name)
    policy = RunPolicy(environment)
    message = PolicyMessage.NO_LOAD.format(target=policy.target)

    reason = policy.skip_reason(SUPPORTED, prod_safe=True, intrusive=False, load=True)
    Verify.value(reason).equals(message)
    with pytest.raises(PermissionError, match=re.escape(message)):
        LoadRunner(environment, USUAL_LOAD).run(ROOT)


def test_private_copy_allows_load() -> None:
    """A private copy accepts a load test."""
    environment = replace(SHOP, availability=Availability.PRIVATE, ui_url=LOCAL_URL, load=LIMITS)
    reason = RunPolicy(environment).skip_reason(
        SUPPORTED, prod_safe=False, intrusive=False, load=True
    )
    Verify.value(reason).equals(None)


def test_public_environment_cannot_be_configured_for_load() -> None:
    """A public site cannot even be given settings for load."""
    with pytest.raises(ValueError, match=re.escape(ConfigMessage.LOAD_IS_PRIVATE)):
        replace(SHOP, load=LIMITS)


PRIVATE_SHOP = replace(SHOP, availability=Availability.PRIVATE, ui_url=LOCAL_URL, load=LIMITS)


def test_load_without_flags_is_the_usual_one() -> None:
    """Without flags, a load test uses the usual load of its environment."""
    Verify.value(RunPolicy(PRIVATE_SHOP).load_plan()).equals(USUAL_LOAD)


def test_flags_change_the_load_up_to_the_limit() -> None:
    """Flags can raise the load to exactly the limit."""
    plan = RunPolicy(PRIVATE_SHOP).load_plan(users=50, spawn_rate=10, seconds=300)
    Verify.value(plan).equals(LoadPlan(users=50, spawn_rate=10, seconds=300))


@pytest.mark.parametrize(
    ("option", "flags", "limit"),
    [
        (Option.USERS, {"users": 51}, 50),
        (Option.USERS, {"users": 0}, 50),
        (Option.SPAWN_RATE, {"spawn_rate": 0}, 50),
        (Option.RUN_TIME, {"seconds": 301}, 300),
    ],
)
def test_load_outside_the_limits_is_refused(
    option: Option, flags: dict[str, int], limit: int
) -> None:
    """Load above the limit, or without any visitors, is refused with the flag and its limit."""
    policy = RunPolicy(PRIVATE_SHOP)
    (value,) = flags.values()
    message = PolicyMessage.LOAD_LIMIT.format(
        option=option, limit=limit, target=policy.target, value=value
    )

    with pytest.raises(ValueError, match=re.escape(message)):
        policy.load_plan(**flags)


def test_public_site_refuses_flags_for_load() -> None:
    """A public site has no load, and refuses the flags for it."""
    policy = RunPolicy(SHOP)

    Verify.value(policy.load_plan()).equals(None)
    with pytest.raises(
        ValueError, match=re.escape(PolicyMessage.NO_LOAD.format(target=policy.target))
    ):
        policy.load_plan(users=1)


def test_visitor_refuses_a_public_address() -> None:
    """A simulated visitor refuses a public address by itself, without help from the settings."""
    # Locust changes Python's networking, so it stays out of this process.
    process = subprocess.run(  # noqa: S603
        [sys.executable, "-c", PUBLIC_VISIT],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    Verify.items(process.stderr).includes(PolicyMessage.LOAD_IS_LOCAL.format(url=SHOP_API_URL))


def test_result_adds_up_every_kind_of_request() -> None:
    """The result of a load test adds up all kinds of requests."""
    Verify.value(LoadResult.from_entries(ENTRIES)).equals(TOTAL)
