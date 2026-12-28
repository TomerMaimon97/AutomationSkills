"""Counts the stored test cases and bugs."""

from dataclasses import replace
from typing import Final

from resources.names import SiteName
from test_runner.server.types.dashboard_page import PageSummary
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

PAGES: Final = """
SELECT content->>'site' AS site, content->>'page' AS page,
    count(*) FILTER (WHERE kind = 'case') AS cases,
    count(linked_test) AS automated,
    count(*) FILTER (
        WHERE kind = 'bug' AND content->>'status' IN ('open', 'in_progress')
    ) AS open_bugs
FROM test_runner.records WHERE content->>'archived' = 'false'
GROUP BY 1, 2 ORDER BY 1, 2 LIMIT 500"""


class DashboardStore:
    """Reads the numbers of the dashboard."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database

    def pages(self) -> list[PageSummary]:
        """Return the numbers of every page that has a case or a bug."""
        rows = self._database.rows(PageSummary, PAGES)
        # The database returns plain text, which the answer would warn about.
        return [replace(row, site=SiteName(row.site)) for row in rows]
