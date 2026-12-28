"""Reusable verifications with clear failure messages.

Each one appears as a step in the Allure report. For page elements, use
Playwright's ``expect`` instead, because it waits and retries.
"""

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Self

import allure
from pydantic import TypeAdapter, ValidationError

from resources.messages import Failure, Step
from utilities.types.response import Response

if TYPE_CHECKING:
    from _typeshed import DataclassInstance


class ResponseVerifier:
    """Verifies one API response.

    Example:
        products = ResponseVerifier(response).has_status(200).fits(ProductList)
    """

    body_limit = 500

    def __init__(self, response: Response) -> None:
        self._response = response

    def has_status(self, expected: int) -> Self:
        """Verify the HTTP status, and show the body when it is wrong."""
        with allure.step(Step.STATUS.format(expected=expected)):
            if self._response.status != expected:
                raise AssertionError(
                    Failure.STATUS.format(
                        expected=expected,
                        actual=self._response.status,
                        url=self._response.url,
                        body=self._response.text()[: self.body_limit],
                    )
                )
        return self

    def fits[Model: DataclassInstance](self, model: type[Model]) -> Model:
        """Verify that the body fits a dataclass, and return it as one."""
        with allure.step(Step.MODEL.format(model=model.__name__)):
            try:
                return TypeAdapter(model).validate_python(self._response.json())
            except ValidationError as error:
                raise AssertionError(
                    Failure.MODEL.format(model=model.__name__, error=error)
                ) from error


class ItemsVerifier[Item]:
    """Verifies a list of items."""

    def __init__(self, items: Sequence[Item]) -> None:
        self._items = items

    def all_match(self, condition: Callable[[Item], bool], description: str) -> None:
        """Verify a condition for every item. An empty list fails, as it proves nothing."""
        with allure.step(Step.EACH.format(description=description)):
            if not self._items:
                raise AssertionError(Failure.EMPTY.format(description=description))
            failed = [item for item in self._items if not condition(item)]
            if failed:
                raise AssertionError(
                    Failure.EACH.format(
                        failed=len(failed),
                        total=len(self._items),
                        description=description,
                        items=failed,
                    )
                )
