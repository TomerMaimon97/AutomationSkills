"""Tests for the reusable verification methods."""

from dataclasses import dataclass

import pytest

from utilities.verifications import (
    SoftVerifications,
    verify_each,
    verify_model,
    verify_status,
)


@dataclass
class FakeResponse:
    """Stands in for a Playwright API response."""

    status: int
    url: str = "https://api.shop.example/products"

    def text(self) -> str:
        """Return a response body."""
        return '{"message": "Something broke"}'


@dataclass(frozen=True, slots=True, kw_only=True)
class Product:
    """A minimal product."""

    name: str
    price: float


def test_status_passes_when_it_matches() -> None:
    verify_status(FakeResponse(200), 200)


def test_status_failure_shows_the_url_and_body() -> None:
    with pytest.raises(AssertionError, match=r"expected 200, got 500.*products.*Something broke"):
        verify_status(FakeResponse(500), 200)


def test_model_returns_the_typed_object() -> None:
    assert verify_model(Product, {"name": "Pliers", "price": 14.15}).price == 14.15


def test_model_failure_names_the_wrong_field() -> None:
    with pytest.raises(AssertionError, match="price"):
        verify_model(Product, {"name": "Pliers", "price": "free"})


def test_each_reports_only_the_items_that_fail() -> None:
    with pytest.raises(AssertionError, match=r"2 of 3 failed: price is at most 20.*34.*50"):
        verify_each([10, 34, 50], lambda price: price <= 20, "price is at most 20")


def test_each_fails_on_an_empty_list() -> None:
    with pytest.raises(AssertionError, match="nothing to verify"):
        verify_each([], lambda _: True, "anything")


def test_soft_verifications_report_every_failure_together() -> None:
    def check_product() -> None:
        with SoftVerifications() as soft:
            soft.equal("Pliers", "Hammer", "title")
            soft.equal(1, 1, "quantity")
            soft.equal(10, 12, "price")

    with pytest.raises(AssertionError, match=r"(?s)2 verifications failed.*title.*price"):
        check_product()


def test_soft_verifications_do_not_hide_another_error() -> None:
    def fail_midway() -> None:
        with SoftVerifications() as soft:
            soft.equal(1, 2, "count")
            raise ValueError("real cause")

    with pytest.raises(ValueError, match="real cause"):
        fail_midway()
