"""Verifies single values."""

from typing import Self

from resources.messages import Check, Failure, Step
from utilities.verifications.base_verifier import BaseVerifier


class ValueVerifier(BaseVerifier):
    """Verifies one value.

    Example:
        Verify.value(products.total, Check.TOTAL).equals(0)
    """

    def __init__(self, actual: object, description: str = Check.VALUE) -> None:
        self._actual = actual
        self._description = description

    def equals(self, expected: object) -> Self:
        """Verify that the value is the expected one."""
        self._require(
            Step.EQUAL.format(description=self._description, expected=expected),
            passed=self._actual == expected,
            failure=Failure.EQUAL.format(
                description=self._description, expected=expected, actual=self._actual
            ),
        )
        return self

    def differs_from(self, unwanted: object) -> Self:
        """Verify that the value is anything except this one."""
        self._require(
            Step.DIFFERENT.format(description=self._description, unwanted=unwanted),
            passed=self._actual != unwanted,
            failure=Failure.DIFFERENT.format(description=self._description, unwanted=unwanted),
        )
        return self
