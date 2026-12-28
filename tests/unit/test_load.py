"""Tests that load can only reach a private copy, and that results add up."""

import re
import subprocess
import sys
from dataclasses import replace

import pytest

from resources.messages import ConfigMessage, PolicyMessage
from resources.names import EnvironmentName, SiteName
from resources.test_data.load import ENTRIES, PUBLIC_VISIT, TOTAL
from resources.test_data.shop import LOCAL_URL, SHOP, SHOP_API_URL, SUPPORTED
from src.shared.policy import RunPolicy
from src.shared.settings import Settings
from src.shared.types.environment import Availability
from utilities.integrations.locust_utils.locust_runner import ROOT, LoadRunner
from utilities.types.load import LoadResult
from utilities.verifications import ItemsVerifier, ValueVerifier


@pytest.mark.parametrize("name", [EnvironmentName.STAGING, EnvironmentName.PROD])
def test_public_environments_refuse_load(name: EnvironmentName) -> None:
    environment = Settings().environment(SiteName.TOOLSHOP, name)
    policy = RunPolicy(environment)
    message = PolicyMessage.NO_LOAD.format(target=policy.target)

    reason = policy.skip_reason(SUPPORTED, prod_safe=True, intrusive=False, load=True)
    ValueVerifier(reason).equals(message)
    with pytest.raises(PermissionError, match=re.escape(message)):
        LoadRunner(environment).run(ROOT, users=1, seconds=1)


def test_private_copy_allows_load() -> None:
    environment = replace(
        SHOP, availability=Availability.PRIVATE, ui_url=LOCAL_URL, allows_load=True
    )
    reason = RunPolicy(environment).skip_reason(
        SUPPORTED, prod_safe=False, intrusive=False, load=True
    )
    ValueVerifier(reason).equals(None)


def test_public_environment_cannot_be_configured_for_load() -> None:
    with pytest.raises(ValueError, match=re.escape(ConfigMessage.LOAD_IS_PRIVATE)):
        replace(SHOP, allows_load=True)


def test_visitor_refuses_a_public_address() -> None:
    # Locust changes Python's networking, so it stays out of this process.
    process = subprocess.run(  # noqa: S603
        [sys.executable, "-c", PUBLIC_VISIT],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )

    ItemsVerifier(process.stderr).includes(PolicyMessage.LOAD_IS_LOCAL.format(url=SHOP_API_URL))


def test_result_adds_up_every_kind_of_request() -> None:
    ValueVerifier(LoadResult.from_entries(ENTRIES)).equals(TOTAL)
