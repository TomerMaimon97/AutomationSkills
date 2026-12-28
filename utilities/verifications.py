"""Reusable verifications with clear failure messages.

Each one appears as a step in the Allure report. ``ElementVerifier``
waits and retries.
"""

import contextlib
import json
from collections.abc import Callable, Collection, Sequence
from typing import TYPE_CHECKING, Self

from pydantic import TypeAdapter, ValidationError

from resources.messages import Check, Failure, Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.integrations.playwright_utils.playwright_browser import BrowserPage, Element
from utilities.types.request import Request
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
        with AllureReport.step(Step.STATUS.format(expected=expected)):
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
        with AllureReport.step(Step.MODEL.format(model=model.__name__)):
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
        with AllureReport.step(Step.EQUAL.format(description=self._description, expected=expected)):
            if self._actual != expected:
                raise AssertionError(
                    Failure.EQUAL.format(
                        description=self._description, expected=expected, actual=self._actual
                    )
                )
        return self

    def differs_from(self, unwanted: object) -> Self:
        """Verify that the value is anything except this one."""
        with AllureReport.step(
            Step.DIFFERENT.format(description=self._description, unwanted=unwanted)
        ):
            if self._actual == unwanted:
                raise AssertionError(
                    Failure.DIFFERENT.format(description=self._description, unwanted=unwanted)
                )
        return self


class ElementVerifier:
    """Verifies elements of a page, and waits for them to become as expected.

    Example:
        ElementVerifier(home_page.product_names, Check.PRODUCT_NAMES).has_count(0)
    """

    def __init__(self, element: Element, description: str) -> None:
        self._element = element
        self._description = description

    def contains_text(self, text: str) -> Self:
        """Verify that the element's text includes this text."""
        with AllureReport.step(
            Step.TEXT_CONTAINED.format(description=self._description, text=text)
        ):
            self._element.should_contain_text(text, self._description)
        return self

    def has_texts(self, texts: Sequence[str]) -> Self:
        """Verify the full text of every element, in order."""
        with AllureReport.step(Step.TEXTS.format(description=self._description, texts=texts)):
            self._element.should_have_texts(texts, self._description)
        return self

    def is_visible(self) -> Self:
        """Verify that exactly one element matches and can be seen."""
        with AllureReport.step(Step.VISIBLE.format(description=self._description)):
            self._element.should_be_visible(self._description)
        return self

    def has_count(self, count: int) -> Self:
        """Verify how many elements match."""
        with AllureReport.step(Step.COUNT.format(description=self._description, count=count)):
            self._element.should_have_count(count, self._description)
        return self

    def is_focused(self) -> Self:
        """Verify that the keyboard focus is on the element."""
        with AllureReport.step(Step.FOCUSED.format(description=self._description)):
            self._element.should_be_focused(self._description)
        return self


class PageVerifier:
    """Verifies where a browser tab is, and waits for it to get there.

    Example:
        PageVerifier(account_page.page).is_at(LoginPage.path)
    """

    def __init__(self, page: BrowserPage) -> None:
        self._page = page

    def is_at(self, path: str) -> Self:
        """Verify that the tab shows this path of the site under test."""
        with AllureReport.step(Step.EQUAL.format(description=Check.PATH, expected=path)):
            self._page.should_be_at(path, Check.PATH)
        return self


class RequestVerifier:
    """Verifies one request that the browser sent. Failures never show its headers.

    Example:
        RequestVerifier(request.value).carries_token(token)
    """

    def __init__(self, request: Request) -> None:
        self._request = request

    def carries_token(self, token: str) -> Self:
        """Verify that the request is signed in with this token."""
        # Compared here: pytest prints the arguments of the function that fails.
        is_sent = self._request.headers.get("authorization") == f"Bearer {token}"
        ValueVerifier(is_sent, Check.SESSION_SENT).equals(expected=True)
        return self


class ItemsVerifier[Item]:
    """Verifies a collection of items."""

    def __init__(self, items: Collection[Item]) -> None:
        self._items = items

    def includes(self, item: Item) -> Self:
        """Verify that an item is present."""
        with AllureReport.step(Step.INCLUDED.format(item=item)):
            if item not in self._items:
                raise AssertionError(Failure.INCLUDED.format(item=item, items=self._items))
        return self

    def excludes(self, item: Item) -> Self:
        """Verify that an item is absent."""
        with AllureReport.step(Step.EXCLUDED.format(item=item)):
            if item in self._items:
                raise AssertionError(Failure.EXCLUDED.format(item=item, items=self._items))
        return self

    def all_match(self, condition: Callable[[Item], bool], description: str) -> Self:
        """Verify a condition for every item. An empty list fails, as it proves nothing."""
        with AllureReport.step(Step.EACH.format(description=description)):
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
