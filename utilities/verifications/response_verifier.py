"""Verifies API responses."""

import contextlib
import json
from http import HTTPStatus
from typing import TYPE_CHECKING, Self

from pydantic import TypeAdapter, ValidationError

from resources.messages import Failure, Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.response import Response

if TYPE_CHECKING:
    from _typeshed import DataclassInstance


class ResponseVerifier:
    """Verifies one API response.

    Example:
        products = Verify.response(response).has_status(200).fits(ProductList)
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

    def is_successful(self) -> Self:
        """Verify that the status is any success, where the exact code is not settled."""
        with AllureReport.step(Step.SUCCESSFUL):
            if self._response.status not in range(200, 300):
                raise AssertionError(
                    Failure.NOT_SUCCESSFUL.format(
                        actual=self._response.status,
                        url=self._response.url,
                        body=self._safe_body(),
                    )
                )
        return self

    def has_no_server_error(self) -> Self:
        """Verify that the server did not crash, where both a success and a refusal are fine."""
        with AllureReport.step(Step.NO_SERVER_ERROR):
            if self._response.status >= HTTPStatus.INTERNAL_SERVER_ERROR:
                raise AssertionError(
                    Failure.SERVER_ERROR.format(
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
