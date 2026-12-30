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
    PRODUCTS_URL,
    QUANTITY_CHECK,
    WRONG_FIELD,
    WRONG_PRICE,
)
from resources.test_data.reports import (
    ALLOW_ORIGIN_HEADER,
    CLEAN_BODY,
    COOKIE_HEADER,
    FOREIGN_ORIGIN,
    LEAKED_SIGN,
    LEAKY_BODY,
    OPEN_HEADERS,
    PASSWORD_BODY,
    PRIVATE_BODY,
    PRIVATE_DATA,
    PRIVATE_VALUE,
    PROTECTED_HEADERS,
    PROTECTIVE_HEADER,
    PROTECTIVE_VALUE,
    REFLECTED_HEADERS,
    SECRET_IN_HEADER,
)
from resources.types.fake_browser import FakeRequest
from resources.types.fake_response import FakeResponse
from resources.types.product import Product
from utilities.verifications.verify import Verify


def test_status_passes_when_it_matches() -> None:
    """The expected status passes."""
    Verify.response(FakeResponse(200)).has_status(200)


def test_status_failure_shows_the_url_and_body() -> None:
    """Another status fails, with the address and the answer."""
    message = Failure.STATUS.format(expected=200, actual=500, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(500)).has_status(200)


@pytest.mark.parametrize("status", [200, 201, 299])
def test_any_success_status_is_successful(status: int) -> None:
    """Every status from 200 to 299 counts as success."""
    Verify.response(FakeResponse(status)).is_successful()


@pytest.mark.parametrize("status", [199, 300, 422, 500])
def test_no_other_status_is_successful(status: int) -> None:
    """A status outside 200 to 299 does not count as success."""
    message = Failure.NOT_SUCCESSFUL.format(actual=status, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(status)).is_successful()


@pytest.mark.parametrize("status", [201, 422, 499])
def test_success_and_refusal_are_no_server_error(status: int) -> None:
    """A status below 500 is no server error."""
    Verify.response(FakeResponse(status)).has_no_server_error()


@pytest.mark.parametrize("status", [500, 503])
def test_server_error_is_reported(status: int) -> None:
    """A status from 500 on is reported as a server error."""
    message = Failure.SERVER_ERROR.format(actual=status, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(status)).has_no_server_error()


@pytest.mark.parametrize("status", [400, 404, 499])
def test_any_refusal_status_is_refused(status: int) -> None:
    """Every status from 400 to 499 counts as a refusal."""
    Verify.response(FakeResponse(status)).is_refused()


@pytest.mark.parametrize("status", [200, 399, 500])
def test_no_other_status_is_refused(status: int) -> None:
    """A status outside 400 to 499 does not count as a refusal."""
    message = Failure.NOT_REFUSED.format(actual=status, url=PRODUCTS_URL, body=ERROR_BODY)

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.response(FakeResponse(status)).is_refused()


def test_refusal_of_one_field_needs_that_field_and_reason() -> None:
    """A refusal must name the expected field and the expected reason."""
    refusal = Verify.response(FakeResponse(422, {NAME_CHECK: [ERROR_BODY]}))

    refusal.refuses_only(NAME_CHECK, ERROR_BODY)
    with pytest.raises(AssertionError):
        refusal.refuses_only(PRICE_CHECK, ERROR_BODY)
    with pytest.raises(AssertionError):
        refusal.refuses_only(NAME_CHECK, OTHER_ERROR)


def test_refusal_of_one_field_rejects_a_second_field() -> None:
    """A refusal that also names a second field fails."""
    both = FakeResponse(422, {NAME_CHECK: [ERROR_BODY], PRICE_CHECK: [ERROR_BODY]})

    with pytest.raises(AssertionError):
        Verify.response(both).refuses_only(NAME_CHECK, ERROR_BODY)


@pytest.mark.parametrize("body", [PRIVATE_BODY, PASSWORD_BODY], ids=["value", "field"])
def test_returned_password_is_noticed_but_not_shown(body: str) -> None:
    """A password in an answer is noticed, and the error does not repeat it."""
    Verify.response(FakeResponse(201)).hides_password(PRIVATE_VALUE)
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(201, body=body)).hides_password(PRIVATE_VALUE)

    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        Verify.items(printed).excludes(PRIVATE_VALUE)


def test_model_failure_hides_the_data() -> None:
    """Data that does not fit fails with the name of the field, and without its value."""
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(200, PRIVATE_DATA)).fits(Product)

    Verify.items(str(caught.value)).includes(WRONG_FIELD)
    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        Verify.items(printed).excludes(PRIVATE_VALUE)


def test_each_item_of_a_list_must_fit_the_model() -> None:
    """Every item of a list is checked, and one wrong item fails the check."""
    fitting = FakeResponse(200, [asdict(PLIERS), asdict(HAMMER)])

    Verify.value(Verify.response(fitting).fits_each(Product)).equals([PLIERS, HAMMER])
    with pytest.raises(AssertionError, match=WRONG_FIELD):
        Verify.response(FakeResponse(200, [asdict(PLIERS), WRONG_PRICE])).fits_each(Product)


def test_model_returns_the_typed_object() -> None:
    """Data that fits comes back as a typed object."""
    Verify.value(Verify.response(FakeResponse(200, asdict(PLIERS))).fits(Product)).equals(PLIERS)


def test_model_failure_names_the_wrong_field() -> None:
    """Data that does not fit fails with the name of the wrong field."""
    with pytest.raises(AssertionError, match=WRONG_FIELD):
        Verify.response(FakeResponse(200, WRONG_PRICE)).fits(Product)


def test_status_failure_hides_secrets() -> None:
    """A wrong status shows the answer without its secrets."""
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(200, body=PRIVATE_BODY)).has_status(401)

    Verify.items(str(caught.value)).includes(HIDDEN_VALUE).excludes(PRIVATE_VALUE)


def test_status_failure_shows_a_body_that_is_not_json() -> None:
    """A wrong status shows an answer that is plain text too."""
    with pytest.raises(AssertionError, match=OTHER_ERROR):
        Verify.response(FakeResponse(500, body=OTHER_ERROR)).has_status(200)


def test_each_reports_only_the_items_that_fail() -> None:
    """A check of every item reports only those that fail."""
    allowed = range(PRICE_LIMIT + 1)
    message = Failure.EACH.format(
        failed=2, total=3, description=PRICE_RULE, expected=allowed, items={1: 34, 2: 50}
    )

    Verify.items(PRICES[:1]).all_in(allowed, PRICE_RULE)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items(PRICES).all_in(allowed, PRICE_RULE)


def test_all_equal_rejects_one_other_item() -> None:
    """One item with another value fails, and equal items pass."""
    message = Failure.EACH.format(
        failed=1, total=3, description=QUANTITY_CHECK, expected=1, items={1: 2}
    )

    Verify.items([1, 1]).all_equal(1, QUANTITY_CHECK)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([1, 2, 1]).all_equal(1, QUANTITY_CHECK)


def test_all_match_rejects_one_text_without_the_pattern() -> None:
    """One text without the pattern fails, and texts that hold it anywhere pass."""
    pattern = re.compile("mm")
    message = Failure.EACH.format(
        failed=1, total=2, description=NAME_CHECK, expected=pattern.pattern, items={1: PLIERS.name}
    )

    Verify.items([HAMMER.name]).all_match(pattern, NAME_CHECK)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([HAMMER.name, PLIERS.name]).all_match(pattern, NAME_CHECK)


def test_each_fails_on_an_empty_list() -> None:
    """A check of every item fails on an empty list, which would prove nothing."""
    message = re.escape(Failure.EMPTY.format(description=PRICE_RULE))
    nothing: list[int] = []

    with pytest.raises(AssertionError, match=message):
        Verify.items(nothing).all_equal(1, PRICE_RULE)
    with pytest.raises(AssertionError, match=message):
        Verify.items(nothing).all_in([1], PRICE_RULE)
    with pytest.raises(AssertionError, match=message):
        Verify.items(nothing).all_match(re.compile(""), PRICE_RULE)


def test_equals_shows_both_values() -> None:
    """Two different values fail, and the error shows both."""
    message = Failure.EQUAL.format(description=PRICE_CHECK, expected=2, actual=1)

    Verify.value(1, PRICE_CHECK).equals(1)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.value(1, PRICE_CHECK).equals(2)


@pytest.mark.parametrize("difference", ["-0.004", "0", "0.004"])
def test_near_accepts_less_than_the_tolerance(difference: str) -> None:
    """A difference below the tolerance passes."""
    Verify.value(1 + Decimal(difference), PRICE_CHECK).is_near(Decimal(1), Decimal("0.005"))


@pytest.mark.parametrize("difference", ["-0.005", "0.005", "1"])
def test_near_rejects_the_tolerance_and_more(difference: str) -> None:
    """A difference of the tolerance or more fails."""
    actual, tolerance = 1 + Decimal(difference), Decimal("0.005")
    message = Failure.NEAR.format(
        description=PRICE_CHECK, tolerance=tolerance, expected=Decimal(1), actual=actual
    )

    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.value(actual, PRICE_CHECK).is_near(Decimal(1), tolerance)


def test_differs_from_rejects_the_unwanted_value() -> None:
    """The unwanted value fails, and any other passes."""
    message = Failure.DIFFERENT.format(description=PRICE_CHECK, unwanted=1)

    Verify.value(1, PRICE_CHECK).differs_from(2)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.value(1, PRICE_CHECK).differs_from(1)


def test_includes_rejects_a_missing_item() -> None:
    """An item that is missing fails, and one that is there passes."""
    message = Failure.INCLUDED.format(item=3, items=[1, 2])

    Verify.items([1, 2]).includes(2)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([1, 2]).includes(3)


def test_excludes_rejects_a_present_item() -> None:
    """An item that is there fails, and one that is missing passes."""
    message = Failure.EXCLUDED.format(item=2, items=[1, 2])

    Verify.items([1, 2]).excludes(3)
    with pytest.raises(AssertionError, match=re.escape(message)):
        Verify.items([1, 2]).excludes(2)


def test_token_failure_hides_both_tokens() -> None:
    """A wrong token fails, and the error shows neither the sent nor the expected one."""
    request = FakeRequest(headers={"authorization": f"Bearer {PRIVATE_VALUE}"})

    Verify.request(request).carries_token(PRIVATE_VALUE)
    with pytest.raises(AssertionError) as caught:
        Verify.request(request).carries_token(OTHER_ERROR)

    # Pytest prints the arguments of the function that failed.
    for printed in (str(caught.value), str(caught.traceback[-1].frame.f_locals)):
        Verify.items(printed).excludes(PRIVATE_VALUE).excludes(OTHER_ERROR)


def test_request_query_must_match_completely() -> None:
    """A request with one more parameter than expected fails."""
    request = FakeRequest(url=f"{PRODUCTS_URL}?name={HAMMER.name}&page=")

    Verify.request(request).asks_for({"name": HAMMER.name, "page": ""})
    with pytest.raises(AssertionError):
        Verify.request(request).asks_for({"name": HAMMER.name})


def test_sent_fields_are_only_those_with_the_prefix() -> None:
    """Only the sent fields with the given prefix are returned, and none at all fails."""
    request = FakeRequest(post_data=json.dumps({"name": HAMMER.name, "price": 1}))

    Verify.value(Verify.request(request).sends_fields("na")).equals({"name": HAMMER.name})
    with pytest.raises(AssertionError):
        Verify.request(request).sends_fields(WRONG_FIELD.upper())


def test_sent_data_may_hold_more_but_not_other_values() -> None:
    """Sent data may hold extra fields, but a wrong or missing one fails."""
    request = FakeRequest(headers={}, post_data='{"a": 1, "b": 2}')

    Verify.request(request).sends({"a": 1})
    for wrong in ({"a": 2}, {"c": 1}):
        with pytest.raises(AssertionError, match="sent data"):
            Verify.request(request).sends(wrong)


def test_soft_verifications_report_every_failure_together() -> None:
    """Soft checks go on after a failure, and report all failures at the end."""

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
    """An error between soft checks is reported as itself."""

    def fail_midway() -> None:
        with Verify.softly() as soft:
            soft.equal(1, 2, QUANTITY_CHECK)
            raise ValueError(OTHER_ERROR)

    with pytest.raises(ValueError, match=OTHER_ERROR):
        fail_midway()


def test_present_header_passes_and_can_require_a_value() -> None:
    """A header that is present passes, and its value can be checked for a text."""
    response = FakeResponse(200, headers=PROTECTED_HEADERS)

    Verify.response(response).has_header(PROTECTIVE_HEADER)
    Verify.response(response).has_header(PROTECTIVE_HEADER, contains=PROTECTIVE_VALUE)


def test_missing_or_wrong_header_fails() -> None:
    """A header that is absent, or whose value lacks the text, fails."""
    with pytest.raises(AssertionError, match=PROTECTIVE_HEADER):
        Verify.response(FakeResponse(200)).has_header(PROTECTIVE_HEADER)
    with pytest.raises(AssertionError, match=FOREIGN_ORIGIN):
        Verify.response(FakeResponse(200, headers=PROTECTED_HEADERS)).has_header(
            PROTECTIVE_HEADER, contains=FOREIGN_ORIGIN
        )


def test_unwanted_header_fails_without_showing_its_secret() -> None:
    """A header that should be absent fails, and the message hides any secret in its value."""
    response = FakeResponse(200, headers=SECRET_IN_HEADER)

    Verify.response(FakeResponse(200)).lacks_header(COOKIE_HEADER)
    with pytest.raises(AssertionError) as caught:
        Verify.response(response).lacks_header(COOKIE_HEADER)

    Verify.items(str(caught.value)).includes(HIDDEN_VALUE).excludes(PRIVATE_VALUE)


def test_header_reflecting_a_foreign_origin_fails() -> None:
    """An open or absent allow-origin passes, but one that echoes the attacker's origin fails."""
    Verify.response(FakeResponse(200, headers=OPEN_HEADERS)).header_excludes(
        ALLOW_ORIGIN_HEADER, FOREIGN_ORIGIN
    )
    Verify.response(FakeResponse(200)).header_excludes(ALLOW_ORIGIN_HEADER, FOREIGN_ORIGIN)
    with pytest.raises(AssertionError, match=FOREIGN_ORIGIN):
        Verify.response(FakeResponse(200, headers=REFLECTED_HEADERS)).header_excludes(
            ALLOW_ORIGIN_HEADER, FOREIGN_ORIGIN
        )


def test_leaked_internals_are_noticed() -> None:
    """A body with a query, a stack trace or a path fails, naming what it found."""
    Verify.response(FakeResponse(200, body=CLEAN_BODY)).hides_internals()
    with pytest.raises(AssertionError) as caught:
        Verify.response(FakeResponse(500, body=LEAKY_BODY)).hides_internals()

    Verify.items(str(caught.value)).includes(LEAKED_SIGN)
