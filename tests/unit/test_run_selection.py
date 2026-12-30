"""Tests for choosing the tests of a run by suite or test case."""

import re
from dataclasses import replace
from pathlib import Path

import pytest

from resources.messages import SelectionMessage
from resources.test_data.run_selection import (
    FOLDER,
    OFFERED,
    SHOP_TEST,
    SMOKE,
    SUITES,
    TESTS,
)
from resources.test_data.shop import SHOP
from src.shared.run_selection import RunSelection
from utilities.verifications.verify import Verify


@pytest.fixture
def selection(tmp_path: Path) -> RunSelection:
    """Choose tests in a project that has one folder of tests."""
    (tmp_path / FOLDER).mkdir(parents=True)
    return RunSelection(replace(SHOP, suites=OFFERED), tmp_path)


def test_finds_an_offered_suite(selection: RunSelection) -> None:
    """A suite that the environment offers can be chosen by its name."""
    Verify.value(selection.suite("smoke", SUITES)).equals(SMOKE)


@pytest.mark.parametrize("name", ["load", "missing"])
def test_refuses_a_suite_that_is_not_offered(selection: RunSelection, name: str) -> None:
    """A suite that is unknown or not offered here is refused, with a list of those that are."""
    message = SelectionMessage.NO_SUITE.format(
        name=name, site=SHOP.site, environment=SHOP.name, offered="contract, smoke"
    )

    with pytest.raises(ValueError, match=re.escape(message)):
        selection.suite(name, SUITES)


def test_refuses_a_suite_without_tests(selection: RunSelection) -> None:
    """A suite whose folder does not exist is refused, and does not pass without tests."""
    message = SelectionMessage.NO_FOLDER.format(name="contract", path="tests/contract")

    with pytest.raises(ValueError, match=re.escape(message)):
        selection.suite("contract", SUITES)


def test_finds_the_test_of_a_case_once(selection: RunSelection) -> None:
    """A test case that is named twice runs once."""
    Verify.value(selection.test_cases(["TC-0001", "TC-0001"], TESTS)).equals([SHOP_TEST])


@pytest.mark.parametrize(
    ("case_id", "message"),
    [
        ("TC-0009", SelectionMessage.NO_TEST.format(id="TC-0009")),
        ("TC-0002", SelectionMessage.OTHER_SITE.format(id="TC-0002", site="bakery")),
    ],
)
def test_refuses_a_case_without_a_test_here(
    selection: RunSelection, case_id: str, message: str
) -> None:
    """A test case without a test, or of another site, is refused with the reason."""
    with pytest.raises(ValueError, match=re.escape(message)):
        selection.test_cases([case_id], TESTS)


@pytest.mark.parametrize(
    ("chosen", "expected"),
    [("", "(smoke)"), ("not security", "(smoke) and (not security)")],
)
def test_keeps_the_marks_that_were_asked_for(chosen: str, expected: str) -> None:
    """Marks that are given with a suite narrow it further."""
    Verify.value(RunSelection.markers(SMOKE, chosen)).equals(expected)


@pytest.mark.parametrize("count", [-1, 4])
def test_refuses_too_many_retries(selection: RunSelection, count: int) -> None:
    """More than three retries, or fewer than none, are refused."""
    message = SelectionMessage.RETRIES.format(limit=3, count=count)

    with pytest.raises(ValueError, match=re.escape(message)):
        selection.retries(count)
