"""Verifies API responses."""

import contextlib
import json
from http import HTTPStatus
from typing import TYPE_CHECKING, NoReturn, Self

from pydantic import TypeAdapter, ValidationError

from resources.messages import Check, Failure, Step
from resources.names import HIDDEN_VALUE, INTERNAL_LEAK_SIGNS
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.security.secret_hider import SecretHider
from utilities.types.response import Response
from utilities.verifications.items_verifier import ItemsVerifier
from utilities.verifications.value_verifier import ValueVerifier

if TYPE_CHECKING:
    from _typeshed import DataclassInstance


class ResponseVerifier:
    """Verifies one API response.

    Example:
        products = Verify.response(response).has_status(200).fits(ProductList)
    """

    body_limit = 500
    _password_field = "password"  # noqa: S105 - the name of a field, not a password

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

    def is_refused(self) -> Self:
        """Verify that the status is any refusal, where the exact code is not settled."""
        with AllureReport.step(Step.REFUSED):
            if self._response.status not in range(400, 500):
                raise AssertionError(
                    Failure.NOT_REFUSED.format(
                        actual=self._response.status,
                        url=self._response.url,
                        body=self._safe_body(),
                    )
                )
        return self

    def has_header(self, name: str, *, contains: str | None = None) -> Self:
        """Verify that a header is present, and optionally that its value contains a text."""
        with AllureReport.step(Step.HEADER.format(name=name)):
            value = self._response.headers.get(name.lower())
            if value is None or (contains is not None and contains.lower() not in value.lower()):
                wanted = f" containing {contains!r}" if contains is not None else ""
                raise AssertionError(
                    Failure.HEADER.format(
                        name=name, wanted=wanted, value=self._safe_header(name, value)
                    )
                )
        return self

    def lacks_header(self, name: str) -> Self:
        """Verify that a header is absent."""
        with AllureReport.step(Step.NO_HEADER.format(name=name)):
            value = self._response.headers.get(name.lower())
            if value is not None:
                raise AssertionError(
                    Failure.UNWANTED_HEADER.format(name=name, value=self._safe_header(name, value))
                )
        return self

    def header_excludes(self, name: str, unwanted: str) -> Self:
        """Verify that a header does not reflect a text, whether it is absent or present.

        Used against reflected origins and hosts, where an echoed attacker value is the risk.
        """
        with AllureReport.step(Step.HEADER_EXCLUDES.format(name=name, unwanted=unwanted)):
            value = self._response.headers.get(name.lower())
            if value is not None and unwanted.lower() in value.lower():
                raise AssertionError(
                    Failure.REFLECTED_HEADER.format(
                        name=name, unwanted=unwanted, value=self._safe_header(name, value)
                    )
                )
        return self

    def hides_internals(self) -> Self:
        """Verify that the body reveals no stack trace, SQL error, query or server path."""
        with AllureReport.step(Step.HIDES_INTERNALS):
            body = self._safe_body()
            found = sorted(sign for sign in INTERNAL_LEAK_SIGNS if sign.lower() in body.lower())
            if found:
                raise AssertionError(
                    Failure.LEAKED_INTERNALS.format(signs=", ".join(found), body=body)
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
        return self._parse(TypeAdapter(model), model.__name__, self._response.json())

    def fits_each[Model: DataclassInstance](self, model: type[Model]) -> list[Model]:
        """Verify that the body is a list whose items fit a dataclass, and return them."""
        items = self._parse(TypeAdapter(list[object]), list.__name__, self._response.json())
        return [self._parse(TypeAdapter(model), model.__name__, item) for item in items]

    def refuses_only(self, field: str, reason: str) -> Self:
        """Verify that the body names problems of one field only, and gives this reason."""
        problems = self._parse(
            TypeAdapter(dict[str, list[str]]), dict.__name__, self._response.json()
        )
        ValueVerifier(set(problems), Check.WRONG_FIELDS).equals({field})
        ItemsVerifier(" ".join(problems[field])).includes(reason)
        return self

    def hides_password(self, password: str) -> Self:
        """Verify that the body has neither this password nor a password field."""
        # Compared here: pytest prints the arguments of the function that fails.
        body = self._response.text()
        is_hidden = password not in body and self._password_field not in body.casefold()
        ValueVerifier(is_hidden, Check.PASSWORD_HIDDEN).equals(expected=True)
        return self

    @classmethod
    def _parse[Data](cls, adapter: TypeAdapter[Data], name: str, data: object) -> Data:
        """Return the data as the type of the adapter, or fail without quoting it."""
        with AllureReport.step(Step.MODEL.format(model=name)):
            try:
                return adapter.validate_python(data)
            except ValidationError as error:
                # Pydantic's own text quotes the data, which may hold a token.
                problems = "; ".join(
                    Failure.FIELD.format(
                        field=".".join(str(part) for part in problem["loc"]), problem=problem["msg"]
                    )
                    for problem in error.errors(include_input=False)
                )
            return cls._fail(name, problems)

    @staticmethod
    def _fail(name: str, problems: str) -> NoReturn:
        """Fail without the data: pytest prints the arguments of the function that fails."""
        raise AssertionError(Failure.MODEL.format(model=name, problems=problems))

    def _safe_body(self) -> str:
        """Return the start of the body, with secrets hidden."""
        text = self._response.text()
        with contextlib.suppress(json.JSONDecodeError):
            text = json.dumps(SecretHider.hide(json.loads(text)), ensure_ascii=False)
        return text[: self.body_limit]

    def _safe_header(self, name: str, value: str | None) -> str:
        """Return a header value for a message, hidden when the header or its value is a secret."""
        if value is None:
            return ""
        if SecretHider.names_a_secret(name):
            return HIDDEN_VALUE
        return SecretHider.hide_in_text(value)[: self.body_limit]
