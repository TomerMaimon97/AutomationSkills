"""Tests for the reusable verification methods."""

import re
from dataclasses import asdict, dataclass

import pytest

from resources.messages import Failure
from resources.test_data.products import (
    ERROR_BODY,
    HAMMER,
    NAME_CHECK,
    OTHER_ERROR,
    PLIERS,
    PRICE_CHECK,
    PRICE_LIMIT,
    PRICE_RULE,
    PRICES,
    PRICES_OVER_LIMIT,
    PRODUCTS_URL,
    QUANTITY_CHECK,
    WRONG_FIELD,
    WRONG_PRICE,
    Product,
)
from utilities.verifications import (
    SoftVerifications,
    verify_each,
    verify_model,
    verify_status,
)


@dataclass(frozen=True, slots=True)
class FakeResponse:
    """Stands in for a Playwright API response."""

    status: int
    url: str = PRODUCTS_URL

    def text(self) -> str:
        """Return a response body."""
        return ERROR_BODY


def test_status_passes_when_it_matches() -> None:
    verify_status(FakeResponse(200), 200)


def test_status_failure_shows_the_url_and_body() -> None:
    message = Failure.STATUS.format(expected=200, actual=500, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        verify_status(FakeResponse(500), 200)


def test_model_returns_the_typed_object() -> None:
    assert verify_model(Product, asdict(PLIERS)) == PLIERS


def test_model_failure_names_the_wrong_field() -> None:
    with pytest.raises(AssertionError, match=WRONG_FIELD):
        verify_model(Product, WRONG_PRICE)


def test_each_reports_only_the_items_that_fail() -> None:
    message = Failure.EACH.format(
        failed=2, total=3, description=PRICE_RULE, items=PRICES_OVER_LIMIT
    )

    with pytest.raises(AssertionError, match=re.escape(message)):
        verify_each(PRICES, lambda price: price <= PRICE_LIMIT, PRICE_RULE)


def test_each_fails_on_an_empty_list() -> None:
    message = Failure.EMPTY.format(description=PRICE_RULE)

    with pytest.raises(AssertionError, match=re.escape(message)):
        verify_each([], lambda _: True, PRICE_RULE)


def test_soft_verifications_report_every_failure_together() -> None:
    def check_product() -> None:
        with SoftVerifications() as soft:
            soft.equal(PLIERS.name, HAMMER.name, NAME_CHECK)
            soft.equal(1, 1, QUANTITY_CHECK)
            soft.equal(PLIERS.price, HAMMER.price, PRICE_CHECK)

    with pytest.raises(AssertionError) as caught:
        check_product()

    message = str(caught.value)
    assert NAME_CHECK in message
    assert PRICE_CHECK in message
    assert QUANTITY_CHECK not in message


def test_soft_verifications_do_not_hide_another_error() -> None:
    def fail_midway() -> None:
        with SoftVerifications() as soft:
            soft.equal(1, 2, QUANTITY_CHECK)
            raise ValueError(OTHER_ERROR)

    with pytest.raises(ValueError, match=OTHER_ERROR):
        fail_midway()
