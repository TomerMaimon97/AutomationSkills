"""Tests for the browser classes that need no browser."""

from typing import Any, cast

import pytest

from resources.names import HIDDEN_VALUE
from resources.test_data.reports import (
    FILL_PROBLEM,
    PAGE_ERROR,
    PAGE_PROBLEM,
    PRIVATE_VALUE,
    RENAMED_PAGE_ERROR,
)
from resources.types.fake_browser import BrokenField, WorkingField
from utilities.integrations.playwright_utils.playwright_element import Element
from utilities.integrations.playwright_utils.playwright_errors import PrivateErrors
from utilities.verifications.verify import Verify


def fail_with(text: str) -> None:
    """Fail as a check that was given this text."""
    with PrivateErrors.hidden():
        raise AssertionError(text)


def test_a_failed_secret_fill_does_not_show_the_text() -> None:
    """When a secret cannot be typed, the error does not show it."""
    field = Element(cast("Any", BrokenField()))

    with pytest.raises(RuntimeError) as caught:
        field.fill_secret(PRIVATE_VALUE)

    Verify.items(str(caught.value)).includes(FILL_PROBLEM).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the text, is printed as well.
    Verify.value(caught.value.__context__).equals(None)


def test_a_failed_page_check_does_not_show_what_was_typed() -> None:
    """When a check of the page fails, the error does not show what was typed in its fields."""
    with pytest.raises(AssertionError) as caught:
        fail_with(PAGE_ERROR)

    Verify.items(str(caught.value)).includes(PAGE_PROBLEM).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the text, is printed as well.
    Verify.value(caught.value.__suppress_context__).equals(expected=True)
    # Pytest prints the arguments of the function that failed.
    Verify.items(str(caught.traceback[-1].frame.getargs())).excludes(PRIVATE_VALUE)


def test_typed_secrets_stay_hidden_when_playwright_changes_its_error() -> None:
    """Typed secrets stay hidden even in an error of a form that we do not know."""
    PrivateErrors.fill(cast("Any", WorkingField()), PRIVATE_VALUE)

    with pytest.raises(AssertionError) as caught, PrivateErrors.hidden():
        raise AssertionError(RENAMED_PAGE_ERROR)

    Verify.items(str(caught.value)).includes(HIDDEN_VALUE).excludes(PRIVATE_VALUE)


def test_an_empty_secret_leaves_later_errors_readable() -> None:
    """An empty secret hides nothing in later errors."""
    PrivateErrors.fill(cast("Any", WorkingField()), "")

    with pytest.raises(AssertionError) as caught, PrivateErrors.hidden():
        raise AssertionError(PAGE_PROBLEM)

    Verify.value(str(caught.value)).equals(PAGE_PROBLEM)
