"""Tests for the rules that decide whether a test may run somewhere."""

import re
from dataclasses import replace

import pytest

from resources.messages import ConfigMessage, PolicyMessage
from resources.names import Marker
from resources.test_data.shop import (
    LOCAL_URL,
    SHOP,
    SHOP_API_URL,
    SUPPORTED,
    UNSUPPORTED,
    UNSUPPORTED_TEXT,
)
from src.shared.policy import RunPolicy
from src.shared.types.environment import Availability
from utilities.verifications.verify import Verify

TARGET = RunPolicy(SHOP).target


def test_target_names_the_site_and_environment() -> None:
    Verify.value(TARGET.split("/")).equals([SHOP.site, SHOP.name])


def test_runs_when_nothing_blocks_it() -> None:
    Verify.value(RunPolicy(SHOP).skip_reason(SUPPORTED, prod_safe=False, intrusive=False)).equals(
        None
    )


def test_skips_and_names_only_the_missing_features() -> None:
    reason = RunPolicy(SHOP).skip_reason(SUPPORTED | UNSUPPORTED, prod_safe=True, intrusive=False)
    Verify.value(reason).equals(
        PolicyMessage.MISSING_FEATURES.format(target=TARGET, features=UNSUPPORTED_TEXT)
    )


def test_unmarked_test_cannot_run_on_prod() -> None:
    reason = RunPolicy(replace(SHOP, prod_safe_only=True)).skip_reason(
        set(), prod_safe=False, intrusive=False
    )
    Verify.value(reason).equals(PolicyMessage.PROD_SAFE_ONLY.format(target=TARGET))


def test_marked_test_runs_on_prod() -> None:
    reason = RunPolicy(replace(SHOP, prod_safe_only=True)).skip_reason(
        set(), prod_safe=True, intrusive=False
    )
    Verify.value(reason).equals(None)


@pytest.mark.parametrize("prod_safe", [True, False])
def test_unavailable_environment_blocks_everything(prod_safe: bool) -> None:
    environment = replace(SHOP, availability=Availability.UNAVAILABLE)
    reason = RunPolicy(environment).skip_reason(set(), prod_safe=prod_safe, intrusive=False)
    Verify.value(reason).equals(PolicyMessage.NOT_AVAILABLE.format(target=TARGET))


@pytest.mark.parametrize("workers", [None, 0, 1, 2])
def test_allows_workers_up_to_the_limit(workers: int | None) -> None:
    Verify.value(RunPolicy(replace(SHOP, max_workers=2)).too_many_workers(workers)).equals(None)


def test_rejects_more_workers_than_the_site_allows() -> None:
    reason = RunPolicy(replace(SHOP, max_workers=2)).too_many_workers(8)
    Verify.value(reason).equals(
        PolicyMessage.TOO_MANY_WORKERS.format(target=TARGET, limit=2, workers=8)
    )


@pytest.mark.parametrize("prod_safe", [True, False])
@pytest.mark.parametrize("availability", [Availability.EXISTS, Availability.STAND_IN])
def test_intrusive_test_never_runs_on_a_public_site(
    availability: Availability, prod_safe: bool
) -> None:
    environment = replace(SHOP, availability=availability)
    reason = RunPolicy(environment).skip_reason(set(), prod_safe=prod_safe, intrusive=True)
    Verify.value(reason).equals(
        PolicyMessage.PRIVATE_ONLY.format(target=TARGET, marker=Marker.INTRUSIVE)
    )


def test_intrusive_test_runs_on_a_private_copy() -> None:
    environment = replace(SHOP, availability=Availability.PRIVATE, ui_url=LOCAL_URL)
    Verify.value(RunPolicy(environment).skip_reason(set(), prod_safe=False, intrusive=True)).equals(
        None
    )


@pytest.mark.parametrize("prod_safe", [True, False])
@pytest.mark.parametrize("availability", [Availability.EXISTS, Availability.STAND_IN])
def test_private_only_test_never_runs_on_a_public_site(
    availability: Availability, prod_safe: bool
) -> None:
    environment = replace(SHOP, availability=availability)
    reason = RunPolicy(environment).skip_reason(
        set(), prod_safe=prod_safe, intrusive=False, private_only=True
    )
    Verify.value(reason).equals(
        PolicyMessage.PRIVATE_ONLY.format(target=TARGET, marker=Marker.PRIVATE_ONLY)
    )


def test_private_only_test_runs_on_a_private_copy() -> None:
    environment = replace(SHOP, availability=Availability.PRIVATE, ui_url=LOCAL_URL)
    reason = RunPolicy(environment).skip_reason(
        set(), prod_safe=False, intrusive=False, private_only=True
    )
    Verify.value(reason).equals(None)


@pytest.mark.parametrize(
    ("ui_url", "api_url"), [(SHOP_API_URL, LOCAL_URL), (LOCAL_URL, SHOP_API_URL)]
)
def test_private_environment_must_have_a_local_address(ui_url: str, api_url: str) -> None:
    message = ConfigMessage.PRIVATE_IS_LOCAL.format(url=SHOP_API_URL)

    with pytest.raises(ValueError, match=re.escape(message)):
        replace(SHOP, availability=Availability.PRIVATE, ui_url=ui_url, api_url=api_url)
