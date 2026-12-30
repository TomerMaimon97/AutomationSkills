"""Verifies collections of items."""

from collections.abc import Collection, Sequence
from re import Pattern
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

    def all_equal(self, expected: Item, description: str) -> Self:
        """Verify that every item is this value."""
        return self._each([item == expected for item in self._items], expected, description)

    def all_in(self, allowed: Collection[Item], description: str) -> Self:
        """Verify that every item is one of these values."""
        return self._each([item in allowed for item in self._items], allowed, description)

    def all_match(self, pattern: Pattern[str], description: str) -> Self:
        """Verify that the pattern is found in every item, which must be texts."""
        return self._each(
            [pattern.search(str(item)) is not None for item in self._items],
            pattern.pattern,
            description,
        )

    def _each(self, passed: Sequence[bool], expected: object, description: str) -> Self:
        """Fail with the items that did not pass. An empty list fails, as it proves nothing."""
        with AllureReport.step(Step.EACH.format(description=description)):
            if not self._items:
                raise AssertionError(Failure.EMPTY.format(description=description))
            failed = {
                position: item
                for position, (item, is_right) in enumerate(zip(self._items, passed, strict=True))
                if not is_right
            }
            if failed:
                raise AssertionError(
                    Failure.EACH.format(
                        failed=len(failed),
                        total=len(self._items),
                        description=description,
                        expected=expected,
                        items=failed,
                    )
                )
        return self
