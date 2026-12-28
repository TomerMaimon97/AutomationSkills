"""Verifies collections of items."""

from collections.abc import Callable, Collection
from typing import Self

from resources.messages import Failure, Step
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.verifications.base_verifier import BaseVerifier


class ItemsVerifier[Item](BaseVerifier):
    """Verifies a collection of items."""

    def __init__(self, items: Collection[Item]) -> None:
        self._items = items

    def includes(self, item: Item) -> Self:
        """Verify that an item is present."""
        self._require(
            Step.INCLUDED.format(item=item),
            passed=item in self._items,
            failure=Failure.INCLUDED.format(item=item, items=self._items),
        )
        return self

    def excludes(self, item: Item) -> Self:
        """Verify that an item is absent."""
        self._require(
            Step.EXCLUDED.format(item=item),
            passed=item not in self._items,
            failure=Failure.EXCLUDED.format(item=item, items=self._items),
        )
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
