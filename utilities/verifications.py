"""Reusable verifications with clear failure messages.

Each one appears as a step in the Allure report. For page elements, use
Playwright's ``expect`` instead, because it waits and retries.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from types import TracebackType
from typing import TYPE_CHECKING, Protocol, Self

import allure
from pydantic import TypeAdapter, ValidationError

from resources.messages import Failure, Step

if TYPE_CHECKING:
    from _typeshed import DataclassInstance

_BODY_LIMIT = 500


class Response(Protocol):
    """The parts of an API response that verifications need."""

    @property
    def status(self) -> int:
        """HTTP status code."""

    @property
    def url(self) -> str:
        """Address that answered."""

    def text(self) -> str:
        """Response body."""


def verify_status(response: Response, expected: int) -> None:
    """Verify the HTTP status, and show the body when it is wrong."""
    with allure.step(Step.STATUS.format(expected=expected)):
        if response.status != expected:
            body = response.text()[:_BODY_LIMIT]
            raise AssertionError(
                Failure.STATUS.format(
                    expected=expected, actual=response.status, url=response.url, body=body
                )
            )


def verify_model[Model: DataclassInstance](model: type[Model], data: object) -> Model:
    """Verify that data fits a dataclass, and return it as one."""
    with allure.step(Step.MODEL.format(model=model.__name__)):
        try:
            return TypeAdapter(model).validate_python(data)
        except ValidationError as error:
            raise AssertionError(Failure.MODEL.format(model=model.__name__, error=error)) from error


def verify_each[Item](
    items: Sequence[Item], condition: Callable[[Item], bool], description: str
) -> None:
    """Verify a condition for every item. An empty list fails, as it proves nothing."""
    with allure.step(Step.EACH.format(description=description)):
        if not items:
            raise AssertionError(Failure.EMPTY.format(description=description))
        failed = [item for item in items if not condition(item)]
        if failed:
            raise AssertionError(
                Failure.EACH.format(
                    failed=len(failed), total=len(items), description=description, items=failed
                )
            )


@dataclass(slots=True)
class SoftVerifications:
    """Check several things, then report every failure together.

    Example:
        with SoftVerifications() as soft:
            soft.equal(product.name, "Pliers", "product name")
            soft.equal(product.price, 14.15, "product price")
    """

    _failures: list[str] = field(default_factory=list, init=False)

    def equal(self, actual: object, expected: object, description: str) -> None:
        """Record a failure if the values differ, and carry on."""
        with allure.step(Step.EQUAL.format(description=description, expected=expected)):
            if actual != expected:
                self._failures.append(
                    Failure.EQUAL.format(description=description, expected=expected, actual=actual)
                )

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        if exception is None and self._failures:
            details = "\n".join(
                Failure.SOFT_ITEM.format(failure=failure) for failure in self._failures
            )
            raise AssertionError(
                Failure.SOFT_SUMMARY.format(count=len(self._failures), details=details)
            )
