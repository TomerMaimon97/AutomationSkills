"""Reusable verifications with clear failure messages.

Each one appears as a step in the Allure report. For page elements, use
Playwright's ``expect`` instead, because it waits and retries.
"""

import contextlib
import json
from collections.abc import Callable, Collection
from typing import TYPE_CHECKING, Self

import allure
from pydantic import TypeAdapter, ValidationError

from resources.messages import Check, Failure, Step
from utilities.integrations.allure_report import AllureReport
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
                        body=self._safe_body(),
                    )
                )
        return self

    def fits[Model: DataclassInstance](self, model: type[Model]) -> Model:
        """Verify that the body fits a dataclass, and return it as one."""
        with allure.step(Step.MODEL.format(model=model.__name__)):
            try:
                return TypeAdapter(model).validate_python(self._response.json())
            except ValidationError as error:
                # Pydantic's own text quotes the data, which may hold a token.
                problems = "; ".join(
                    Failure.FIELD.format(
                        field=".".join(map(str, problem["loc"])), problem=problem["msg"]
                    )
                    for problem in error.errors(include_input=False)
                )
                raise AssertionError(
                    Failure.MODEL.format(model=model.__name__, problems=problems)
                ) from None

    def _safe_body(self) -> str:
        """Return the start of the body, with secrets hidden."""
        text = self._response.text()
        with contextlib.suppress(json.JSONDecodeError):
            text = json.dumps(AllureReport.hide_secrets(json.loads(text)), ensure_ascii=False)
        return text[: self.body_limit]


class ValueVerifier:
    """Verifies one value.

    Example:
        ValueVerifier(products.total, Check.TOTAL).equals(0)
    """

    def __init__(self, actual: object, description: str = Check.VALUE) -> None:
        self._actual = actual
        self._description = description

    def equals(self, expected: object) -> Self:
        """Verify that the value is the expected one."""
        with allure.step(Step.EQUAL.format(description=self._description, expected=expected)):
            if self._actual != expected:
                raise AssertionError(
                    Failure.EQUAL.format(
                        description=self._description, expected=expected, actual=self._actual
                    )
                )
        return self

    def differs_from(self, unwanted: object) -> Self:
        """Verify that the value is anything except this one."""
        with allure.step(Step.DIFFERENT.format(description=self._description, unwanted=unwanted)):
            if self._actual == unwanted:
                raise AssertionError(
                    Failure.DIFFERENT.format(description=self._description, unwanted=unwanted)
                )
        return self


class ItemsVerifier[Item]:
    """Verifies a collection of items."""

    def __init__(self, items: Collection[Item]) -> None:
        self._items = items

    def includes(self, item: Item) -> Self:
        """Verify that an item is present."""
        with allure.step(Step.INCLUDED.format(item=item)):
            if item not in self._items:
                raise AssertionError(Failure.INCLUDED.format(item=item, items=self._items))
        return self

    def excludes(self, item: Item) -> Self:
        """Verify that an item is absent."""
        with allure.step(Step.EXCLUDED.format(item=item)):
            if item in self._items:
                raise AssertionError(Failure.EXCLUDED.format(item=item, items=self._items))
        return self

    def all_match(self, condition: Callable[[Item], bool], description: str) -> Self:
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
        return self
