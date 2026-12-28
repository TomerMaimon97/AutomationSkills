"""Tests for the reusable verification methods."""

import json
import re
from dataclasses import asdict
from decimal import Decimal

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
from resources.test_data.reports import PASSWORD_BODY, PRIVATE_BODY, PRIVATE_DATA, PRIVATE_VALUE
from resources.types.fake_browser import FakeRequest
from resources.types.fake_response import FakeResponse
from resources.types.product import Product
from utilities.verifications.verify import Verify


def test_status_passes_when_it_matches() -> None:
    Verify.response(FakeResponse(200)).has_status(200)


def test_status_failure_shows_the_url_and_body() -> None:
    message = Failure.STATUS.format(expected=200, actual=500, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(500)).has_status(200)


@pytest.mark.parametrize("status", [200, 201, 299])
def test_any_success_status_is_successful(status: int) -> None:
    Verify.response(FakeResponse(status)).is_successful()


@pytest.mark.parametrize("status", [199, 300, 422, 500])
def test_no_other_status_is_successful(status: int) -> None:
    message = Failure.NOT_SUCCESSFUL.format(actual=status, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(status)).is_successful()


@pytest.mark.parametrize("status", [201, 422, 499])
def test_success_and_refusal_are_no_server_error(status: int) -> None:
    Verify.response(FakeResponse(status)).has_no_server_error()


@pytest.mark.parametrize("status", [500, 503])
def test_server_error_is_reported(status: int) -> None:
    message = Failure.SERVER_ERROR.format(actual=status, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(status)).has_no_server_error()


@pytest.mark.parametrize("status", [400, 404, 499])
def test_any_refusal_status_is_refused(status: int) -> None:
    Verify.response(FakeResponse(status)).is_refused()


@pytest.mark.parametrize("status", [200, 399, 500])
def test_no_other_status_is_refused(status: int) -> None:
    message = Failure.NOT_REFUSED.format(actual=status, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(status)).is_refused()


def test_refusal_of_one_field_needs_that_field_and_reason() -> None:
    refusal = Verify.response(FakeResponse(422, {NAME_CHECK: [ERROR_BODY]}))

    refusal.refuses_only(NAME_CHECK, ERROR_BODY)
    with pytest.raises(AssertionError):
        refusal.refuses_only(PRICE_CHECK, ERROR_BODY)
    with pytest.raises(AssertionError):
        refusal.refuses_only(NAME_CHECK, OTHER_ERROR)


def test_refusal_of_one_field_rejects_a_second_field() -> None:
    both = FakeResponse(422, {NAME_CHECK: [ERROR_BODY], PRICE_CHECK: [ERROR_BODY]})

    with pytest.raises(AssertionError):
        Verify.response(both).refuses_only(NAME_CHECK, ERROR_BODY)


@pytest.mark.parametrize("body", [PRIVATE_BODY, PASSWORD_BODY], ids=["value", "field"])
def test_returned_password_is_noticed_but_not_shown(body: str) -> None:
    Verify.response(FakeResponse(201)).hides_password(PRIVATE_VALUE)
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(201, body=body)).hides_password(PRIVATE_VALUE)

    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        Verify.items(printed).excludes(PRIVATE_VALUE)


def test_model_failure_hides_the_data() -> None:
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(200, PRIVATE_DATA)).fits(Product)

    Verify.items(str(caught.value)).includes(WRONG_FIELD)
    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        Verify.items(printed).excludes(PRIVATE_VALUE)


def test_each_item_of_a_list_must_fit_the_model() -> None:
    fitting = FakeResponse(200, [asdict(PLIERS), asdict(HAMMER)])

    Verify.value(Verify.response(fitting).fits_each(Product)).equals([PLIERS, HAMMER])
    with pytest.raises(AssertionError, match=WRONG_FIELD):
        Verify.response(FakeResponse(200, [asdict(PLIERS), WRONG_PRICE])).fits_each(Product)


def test_model_returns_the_typed_object() -> None:
    Verify.value(Verify.response(FakeResponse(200, asdict(PLIERS))).fits(Product)).equals(PLIERS)


def test_model_failure_names_the_wrong_field() -> None:
    with pytest.raises(AssertionError, match=WRONG_FIELD):
        Verify.response(FakeResponse(200, WRONG_PRICE)).fits(Product)


def test_status_failure_hides_secrets() -> None:
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(200, body=PRIVATE_BODY)).has_status(401)

    Verify.items(str(caught.value)).includes(HIDDEN_VALUE).excludes(PRIVATE_VALUE)


def test_status_failure_shows_a_body_that_is_not_json() -> None:
    with pytest.raises(AssertionError, match=OTHER_ERROR):
        Verify.response(FakeResponse(500, body=OTHER_ERROR)).has_status(200)


def test_each_reports_only_the_items_that_fail() -> None:
    message = Failure.EACH.format(
        failed=2, total=3, description=PRICE_RULE, items=PRICES_OVER_LIMIT
    )

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items(PRICES).all_match(lambda price: price <= PRICE_LIMIT, PRICE_RULE)


def test_each_fails_on_an_empty_list() -> None:
    message = Failure.EMPTY.format(description=PRICE_RULE)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([]).all_match(lambda _: True, PRICE_RULE)


def test_equals_shows_both_values() -> None:
    message = Failure.EQUAL.format(description=PRICE_CHECK, expected=2, actual=1)

    Verify.value(1, PRICE_CHECK).equals(1)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.value(1, PRICE_CHECK).equals(2)


@pytest.mark.parametrize("difference", ["-0.004", "0", "0.004"])
def test_near_accepts_less_than_the_tolerance(difference: str) -> None:
    Verify.value(1 + Decimal(difference), PRICE_CHECK).is_near(Decimal(1), Decimal("0.005"))


@pytest.mark.parametrize("difference", ["-0.005", "0.005", "1"])
def test_near_rejects_the_tolerance_and_more(difference: str) -> None:
    actual, tolerance = 1 + Decimal(difference), Decimal("0.005")
    message = Failure.NEAR.format(
        description=PRICE_CHECK, tolerance=tolerance, expected=Decimal(1), actual=actual
    )

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.value(actual, PRICE_CHECK).is_near(Decimal(1), tolerance)


def test_differs_from_rejects_the_unwanted_value() -> None:
    message = Failure.DIFFERENT.format(description=PRICE_CHECK, unwanted=1)

    Verify.value(1, PRICE_CHECK).differs_from(2)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.value(1, PRICE_CHECK).differs_from(1)


def test_includes_rejects_a_missing_item() -> None:
    message = Failure.INCLUDED.format(item=3, items=[1, 2])

    Verify.items([1, 2]).includes(2)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([1, 2]).includes(3)


def test_excludes_rejects_a_present_item() -> None:
    message = Failure.EXCLUDED.format(item=2, items=[1, 2])

    Verify.items([1, 2]).excludes(3)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([1, 2]).excludes(2)


def test_token_failure_hides_both_tokens() -> None:
    request = FakeRequest(headers={"authorization": f"Bearer {PRIVATE_VALUE}"})

    Verify.request(request).carries_token(PRIVATE_VALUE)
    with pytest.raises(AssertionError) as caught:
        Verify.request(request).carries_token(OTHER_ERROR)

    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        Verify.items(printed).excludes(PRIVATE_VALUE).excludes(OTHER_ERROR)


def test_request_query_must_match_completely() -> None:
    request = FakeRequest(url=f"{PRODUCTS_URL}?name={HAMMER.name}&page=")

    Verify.request(request).asks_for({"name": HAMMER.name, "page": ""})
    with pytest.raises(AssertionError):
        Verify.request(request).asks_for({"name": HAMMER.name})


def test_sent_fields_are_only_those_with_the_prefix() -> None:
    request = FakeRequest(post_data=json.dumps({"name": HAMMER.name, "price": 1}))

    Verify.value(Verify.request(request).sends_fields("na")).equals({"name": HAMMER.name})
    with pytest.raises(AssertionError):
        Verify.request(request).sends_fields(WRONG_FIELD.upper())


def test_sent_data_may_hold_more_but_not_other_values() -> None:
    request = FakeRequest(headers={}, post_data='{"a": 1, "b": 2}')

    Verify.request(request).sends({"a": 1})
    for wrong in ({"a": 2}, {"c": 1}):
        with pytest.raises(AssertionError, match="sent data"):
            Verify.request(request).sends(wrong)


def test_soft_verifications_report_every_failure_together() -> None:
    def check_product() -> None:
        with Verify.softly() as soft:
            soft.equal(PLIERS.name, HAMMER.name, NAME_CHECK)
            soft.equal(1, 1, QUANTITY_CHECK)
            soft.equal(PLIERS.price, HAMMER.price, PRICE_CHECK)

    with pytest.raises(AssertionError) as caught:
        check_product()

    message = str(caught.value)
    Verify.items(message).includes(NAME_CHECK).includes(PRICE_CHECK).excludes(QUANTITY_CHECK)


def test_soft_verifications_do_not_hide_another_error() -> None:
    def fail_midway() -> None:
        with Verify.softly() as soft:
            soft.equal(1, 2, QUANTITY_CHECK)
            raise ValueError(OTHER_ERROR)

    with pytest.raises(ValueError, match=OTHER_ERROR):
        fail_midway()
