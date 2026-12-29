"""Reads the test plans, and what they do not cover yet."""

from pathlib import Path
from typing import Final

from pydantic import TypeAdapter

from resources.names import SiteName
from test_runner.server.types.plans_page import Gap, PlannedCase, PlanRule, PlanSummary
from test_runner.server.types.record import JsonRow
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

# The website uses the same file.
RULES: Final = Path(__file__).resolve().parents[2] / "web" / "src" / "kinds" / "plans.json"
CASES: Final = """
SELECT jsonb_build_object(
    'id', id, 'site', content->'site', 'page', content->'page', 'level', content->'level',
    'tags', coalesce(content->'tags', '[]'), 'is_automated', linked_test IS NOT NULL
) AS data
FROM test_runner.records
WHERE kind = 'case' AND content->>'archived' = 'false'
    AND (%(site)s::text IS NULL OR content->>'site' = %(site)s)
ORDER BY id"""
GAPS: Final = """
SELECT jsonb_build_object('requirement', requirement, 'cases', jsonb_agg(id ORDER BY id)) AS data
FROM test_runner.records, jsonb_array_elements_text(content->'requirements') AS requirement
WHERE kind = 'case' AND content->>'archived' = 'false'
    AND (%(site)s::text IS NULL OR content->>'site' = %(site)s)
GROUP BY content->>'site', requirement HAVING count(linked_test) = 0
ORDER BY requirement"""


class PlanStore:
    """Applies the rules of the plans to the stored cases."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database

    def plans(self, site: SiteName | None = None) -> list[PlanSummary]:
        """Return every plan that has cases on the site, or on any."""
        rows = self._database.rows(JsonRow, CASES, {"site": site})
        cases = [TypeAdapter(PlannedCase).validate_python(row.data) for row in rows]
        rules = TypeAdapter(tuple[PlanRule, ...]).validate_json(RULES.read_bytes())
        plans = [self._plan(rule, cases) for rule in rules]
        return [plan for plan in plans if plan.cases]

    def gaps(self, site: SiteName | None = None) -> list[Gap]:
        """Return the requirements for which no case is automated."""
        rows = self._database.rows(JsonRow, GAPS, {"site": site})
        return [TypeAdapter(Gap).validate_python(row.data) for row in rows]

    @classmethod
    def _plan(cls, rule: PlanRule, cases: list[PlannedCase]) -> PlanSummary:
        own = [case for case in cases if cls._includes(rule, case)]
        missing = tuple(case.id for case in own if not case.is_automated)
        return PlanSummary(
            id=rule.id,
            name=rule.name,
            goal=rule.goal,
            automated=len(own) - len(missing),
            cases=tuple(case.id for case in own),
            not_automated=missing,
        )

    @staticmethod
    def _includes(rule: PlanRule, case: PlannedCase) -> bool:
        """Decide like ``includes`` in plans.ts."""
        return (
            case.site in rule.sites
            or (case.site is not SiteName.TEST_RUNNER and case.page in rule.shop_pages)
            or case.level in rule.levels
            or not set(rule.tags).isdisjoint(case.tags)
        )
