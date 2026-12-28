"""Several checks whose failures are reported together."""

from dataclasses import dataclass, field
from types import TracebackType
from typing import Self

from resources.messages import Failure, Step
from utilities.integrations.allure_utils.allure_report import AllureReport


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
        with AllureReport.step(Step.EQUAL.format(description=description, expected=expected)):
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
