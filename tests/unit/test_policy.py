"""Tests for the rules that decide whether a test may run somewhere."""

from dataclasses import replace

import pytest

from resources.messages import PolicyMessage
from resources.test_data.shop import SHOP, SUPPORTED, UNSUPPORTED, UNSUPPORTED_TEXT
from src.shared.policy import skip_reason, target_of, too_many_workers
from src.shared.types.environment import Availability

TARGET = target_of(SHOP)


def test_target_names_the_site_and_environment() -> None:
    assert TARGET.split("/") == [SHOP.site, SHOP.name]


def test_runs_when_nothing_blocks_it() -> None:
    assert skip_reason(SHOP, SUPPORTED, prod_safe=False) is None


def test_skips_and_names_only_the_missing_features() -> None:
    reason = skip_reason(SHOP, SUPPORTED | UNSUPPORTED, prod_safe=True)
    assert reason == PolicyMessage.MISSING_FEATURES.format(target=TARGET, features=UNSUPPORTED_TEXT)


def test_unmarked_test_cannot_run_on_prod() -> None:
    reason = skip_reason(replace(SHOP, prod_safe_only=True), set(), prod_safe=False)
    assert reason == PolicyMessage.PROD_SAFE_ONLY.format(target=TARGET)


def test_marked_test_runs_on_prod() -> None:
    assert skip_reason(replace(SHOP, prod_safe_only=True), set(), prod_safe=True) is None


@pytest.mark.parametrize("prod_safe", [True, False])
def test_unavailable_environment_blocks_everything(prod_safe: bool) -> None:
    environment = replace(SHOP, availability=Availability.UNAVAILABLE)
    reason = skip_reason(environment, set(), prod_safe=prod_safe)
    assert reason == PolicyMessage.NOT_AVAILABLE.format(target=TARGET)


@pytest.mark.parametrize("workers", [None, 0, 1, 2])
def test_allows_workers_up_to_the_limit(workers: int | None) -> None:
    assert too_many_workers(replace(SHOP, max_workers=2), workers) is None


def test_rejects_more_workers_than_the_site_allows() -> None:
    reason = too_many_workers(replace(SHOP, max_workers=2), 8)
    assert reason == PolicyMessage.TOO_MANY_WORKERS.format(target=TARGET, limit=2, workers=8)


@pytest.mark.parametrize("prod_safe", [True, False])
@pytest.mark.parametrize("availability", [Availability.EXISTS, Availability.STAND_IN])
def test_intrusive_test_never_runs_on_a_public_site(
    availability: Availability, prod_safe: bool
) -> None:
    environment = replace(SHOP, availability=availability)
    reason = skip_reason(environment, set(), prod_safe=prod_safe, intrusive=True)
    assert reason == PolicyMessage.PRIVATE_ONLY.format(target=TARGET)


def test_intrusive_test_runs_on_a_private_copy() -> None:
    environment = replace(SHOP, availability=Availability.PRIVATE)
    assert skip_reason(environment, set(), prod_safe=False, intrusive=True) is None
