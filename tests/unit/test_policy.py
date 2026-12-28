"""Tests for the rules that decide whether a test may run somewhere."""

import pytest

from automation.shared.policy import skip_reason
from automation.shared.settings import Availability, Environment


def make_environment(
    *, availability: Availability = Availability.EXISTS, prod_safe_only: bool = False
) -> Environment:
    """Build an environment that supports products only."""
    return Environment(
        site="shop",
        name="prod",
        label="Shop",
        availability=availability,
        ui_url="https://shop.example",
        features=frozenset({"products"}),
        prod_safe_only=prod_safe_only,
    )


def test_runs_when_nothing_blocks_it() -> None:
    assert skip_reason(make_environment(), {"products"}, prod_safe=False) is None


def test_skips_and_names_the_missing_features() -> None:
    reason = skip_reason(make_environment(), {"products", "totp", "carts"}, prod_safe=True)
    assert reason == "shop/prod does not support: carts, totp"


def test_unmarked_test_cannot_run_on_prod() -> None:
    reason = skip_reason(make_environment(prod_safe_only=True), set(), prod_safe=False)
    assert reason == "shop/prod only runs tests marked prod_safe"


def test_marked_test_runs_on_prod() -> None:
    assert skip_reason(make_environment(prod_safe_only=True), set(), prod_safe=True) is None


@pytest.mark.parametrize("prod_safe", [True, False])
def test_unavailable_environment_blocks_everything(prod_safe: bool) -> None:
    environment = make_environment(availability=Availability.UNAVAILABLE)
    assert skip_reason(environment, set(), prod_safe=prod_safe) == "shop/prod is not available"
