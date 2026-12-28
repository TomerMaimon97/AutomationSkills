"""Tests for the reusable verification methods."""

import re
from dataclasses import asdict

import pytest

from resources.messages import Failure
from resources.names import HIDDEN_VALUE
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
)
from resources.test_data.reports import PRIVATE_BODY, PRIVATE_DATA, PRIVATE_VALUE
from resources.types.fake_browser import FakeRequest
from resources.types.fake_response import FakeResponse
from resources.types.product import Product
from utilities.types.soft_verifications import SoftVerifications
from utilities.verifications import (
    ItemsVerifier,
    RequestVerifier,
    ResponseVerifier,
    ValueVerifier,
)


def test_status_passes_when_it_matches() -> None:
    ResponseVerifier(FakeResponse(200)).has_status(200)


def test_status_failure_shows_the_url_and_body() -> None:
    message = Failure.STATUS.format(expected=200, actual=500, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        ResponseVerifier(FakeResponse(500)).has_status(200)


def test_model_returns_the_typed_object() -> None:
    ValueVerifier(ResponseVerifier(FakeResponse(200, asdict(PLIERS))).fits(Product)).equals(PLIERS)


def test_model_failure_names_the_wrong_field() -> None:
    with pytest.raises(AssertionError, match=WRONG_FIELD):
        ResponseVerifier(FakeResponse(200, WRONG_PRICE)).fits(Product)


def test_status_failure_hides_secrets() -> None:
    with pytest.raises(AssertionError) as caught:
        ResponseVerifier(FakeResponse(200, body=PRIVATE_BODY)).has_status(401)

    ItemsVerifier(str(caught.value)).includes(HIDDEN_VALUE).excludes(PRIVATE_VALUE)


def test_status_failure_shows_a_body_that_is_not_json() -> None:
    with pytest.raises(AssertionError, match=OTHER_ERROR):
        ResponseVerifier(FakeResponse(500, body=OTHER_ERROR)).has_status(200)


def test_model_failure_hides_the_data() -> None:
    with pytest.raises(AssertionError) as caught:
        ResponseVerifier(FakeResponse(200, PRIVATE_DATA)).fits(Product)

    ItemsVerifier(str(caught.value)).includes(WRONG_FIELD).excludes(PRIVATE_VALUE)


def test_each_reports_only_the_items_that_fail() -> None:
    message = Failure.EACH.format(
        failed=2, total=3, description=PRICE_RULE, items=PRICES_OVER_LIMIT
    )

    with pytest.raises(AssertionError, match=re.escape(message)):
        ItemsVerifier(PRICES).all_match(lambda price: price <= PRICE_LIMIT, PRICE_RULE)


def test_each_fails_on_an_empty_list() -> None:
    message = Failure.EMPTY.format(description=PRICE_RULE)

    with pytest.raises(AssertionError, match=re.escape(message)):
        ItemsVerifier([]).all_match(lambda _: True, PRICE_RULE)


def test_equals_shows_both_values() -> None:
    message = Failure.EQUAL.format(description=PRICE_CHECK, expected=2, actual=1)

    ValueVerifier(1, PRICE_CHECK).equals(1)
    with pytest.raises(AssertionError, match=re.escape(message)):
        ValueVerifier(1, PRICE_CHECK).equals(2)


def test_differs_from_rejects_the_unwanted_value() -> None:
    message = Failure.DIFFERENT.format(description=PRICE_CHECK, unwanted=1)

    ValueVerifier(1, PRICE_CHECK).differs_from(2)
    with pytest.raises(AssertionError, match=re.escape(message)):
        ValueVerifier(1, PRICE_CHECK).differs_from(1)


def test_includes_rejects_a_missing_item() -> None:
    message = Failure.INCLUDED.format(item=3, items=[1, 2])

    ItemsVerifier([1, 2]).includes(2)
    with pytest.raises(AssertionError, match=re.escape(message)):
        ItemsVerifier([1, 2]).includes(3)


def test_excludes_rejects_a_present_item() -> None:
    message = Failure.EXCLUDED.format(item=2, items=[1, 2])

    ItemsVerifier([1, 2]).excludes(3)
    with pytest.raises(AssertionError, match=re.escape(message)):
        ItemsVerifier([1, 2]).excludes(2)


def test_token_failure_hides_both_tokens() -> None:
    request = FakeRequest(headers={"authorization": f"Bearer {PRIVATE_VALUE}"})

    RequestVerifier(request).carries_token(PRIVATE_VALUE)
    with pytest.raises(AssertionError) as caught:
        RequestVerifier(request).carries_token(OTHER_ERROR)

    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        ItemsVerifier(printed).excludes(PRIVATE_VALUE).excludes(OTHER_ERROR)


def test_soft_verifications_report_every_failure_together() -> None:
    def check_product() -> None:
        with SoftVerifications() as soft:
            soft.equal(PLIERS.name, HAMMER.name, NAME_CHECK)
            soft.equal(1, 1, QUANTITY_CHECK)
            soft.equal(PLIERS.price, HAMMER.price, PRICE_CHECK)

    with pytest.raises(AssertionError) as caught:
        check_product()

    message = str(caught.value)
    ItemsVerifier(message).includes(NAME_CHECK).includes(PRICE_CHECK).excludes(QUANTITY_CHECK)


def test_soft_verifications_do_not_hide_another_error() -> None:
    def fail_midway() -> None:
        with SoftVerifications() as soft:
            soft.equal(1, 2, QUANTITY_CHECK)
            raise ValueError(OTHER_ERROR)

    with pytest.raises(ValueError, match=OTHER_ERROR):
        fail_midway()
