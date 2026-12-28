"""Chooses which tests a run holds, by suite or by test case."""

from collections.abc import Mapping, Sequence
from pathlib import Path

from resources.messages import SelectionMessage
from src.shared.types.environment import Environment
from src.shared.types.suite import Suite


class RunSelection:
    """Finds the tests behind a name, for one environment.

    Every method raises ``ValueError`` with the reason when the choice is not possible.
    """

    max_retries = 3

    def __init__(self, environment: Environment, root: Path) -> None:
        self._environment = environment
        self._root = root

    def suite(self, name: str, suites: Mapping[str, Suite]) -> Suite:
        """Return a suite that the environment offers."""
        offered = self._environment.suites & suites.keys()
        if name not in offered:
            raise ValueError(
                SelectionMessage.NO_SUITE.format(
                    name=name,
                    site=self._environment.site,
                    environment=self._environment.name,
                    offered=", ".join(sorted(offered)),
                )
            )
        for path in suites[name].paths:
            if not (self._root / path).is_dir():
                raise ValueError(SelectionMessage.NO_FOLDER.format(name=name, path=path))
        return suites[name]

    def test_cases(self, ids: Sequence[str], tests: Mapping[str, str]) -> list[str]:
        """Return the tests that automate these cases of the chosen site."""
        for case_id in ids:
            if case_id not in tests:
                raise ValueError(SelectionMessage.NO_TEST.format(id=case_id))
            site = Path(tests[case_id].partition("::")[0]).parent.name
            if site != self._environment.site:
                raise ValueError(SelectionMessage.OTHER_SITE.format(id=case_id, site=site))
        return [tests[case_id] for case_id in dict.fromkeys(ids)]

    def retries(self, count: int) -> int:
        """Return how often a failed test may be repeated."""
        if not 0 <= count <= self.max_retries:
            raise ValueError(SelectionMessage.RETRIES.format(limit=self.max_retries, count=count))
        return count

    @staticmethod
    def markers(suite: Suite, chosen: str) -> str:
        """Combine the marks of a suite with those that were asked for."""
        return " and ".join(f"({marks})" for marks in (suite.markers, chosen) if marks)
