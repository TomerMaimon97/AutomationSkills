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
from resources.types.fake_browser import BrokenField
from utilities.integrations.playwright_utils.playwright_browser import Element, PrivateErrors
from utilities.verifications import ItemsVerifier, ValueVerifier


def test_a_failed_secret_fill_does_not_show_the_text() -> None:
    field = Element(cast("Any", BrokenField()))

    with pytest.raises(RuntimeError) as caught:
        field.fill_secret(PRIVATE_VALUE)

    ItemsVerifier(str(caught.value)).includes(FILL_PROBLEM).excludes(PRIVATE_VALUE)
    # Otherwise the original error, with the text, is printed as well.
    ValueVerifier(caught.value.__context__).equals(None)


def test_a_failed_page_check_does_not_show_what_was_typed() -> None:
    def fail() -> None:
        raise AssertionError(PAGE_ERROR)

    with pytest.raises(AssertionError) as caught:
        PrivateErrors.verify(fail)

    ItemsVerifier(str(caught.value)).includes(PAGE_PROBLEM).excludes(PRIVATE_VALUE)
    ValueVerifier(caught.value.__context__).equals(None)


def test_typed_secrets_stay_hidden_when_playwright_changes_its_error() -> None:
    def fail() -> None:
        raise AssertionError(RENAMED_PAGE_ERROR)

    PrivateErrors.enter(lambda _: None, PRIVATE_VALUE)
    with pytest.raises(AssertionError) as caught:
        PrivateErrors.verify(fail)

    ItemsVerifier(str(caught.value)).includes(HIDDEN_VALUE).excludes(PRIVATE_VALUE)
