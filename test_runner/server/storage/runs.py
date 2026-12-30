"""Stores finished test runs."""

import json
from collections import Counter
from collections.abc import Sequence
from typing import Final

from pydantic import TypeAdapter

from resources.messages import ServerMessage
from test_runner.server.storage.records import RecordConflictError, RecordNotFoundError
from test_runner.server.types.record import JsonRow, NumberRow
from test_runner.server.types.runs_page import (
    CaseResult,
    ResultStatus,
    Run,
    RunContent,
    RunFilter,
    RunList,
    RunResult,
    RunSummary,
)
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

PAGE_SIZE: Final = 50
MATCHES: Final = """
FROM test_runner.runs
WHERE (%(site)s::text IS NULL OR site = %(site)s)
    AND (%(environment)s::text IS NULL OR environment = %(environment)s)"""
COUNT: Final = "SELECT count(*) AS number" + MATCHES
FIND: Final = (
    "SELECT to_jsonb(runs) AS data"
    + MATCHES
    + " ORDER BY started_at DESC, id DESC LIMIT %(limit)s OFFSET %(offset)s"
)
READ: Final = """
SELECT to_jsonb(runs) || jsonb_build_object('results', (
    SELECT jsonb_agg(content ORDER BY position)
    FROM test_runner.run_results WHERE run_id = runs.id
)) AS data
FROM test_runner.runs WHERE id = %s"""
LATEST: Final = """
SELECT content || jsonb_build_object('run', to_jsonb(runs)) AS data
FROM test_runner.run_results JOIN test_runner.runs ON runs.id = run_results.run_id
WHERE case_id = %s ORDER BY started_at DESC, runs.id DESC, position LIMIT 10"""
ADD: Final = """
INSERT INTO test_runner.runs (site, environment, commit, started_at, finished_at, counts)
VALUES (
    %(site)s, %(environment)s, %(commit)s, %(started_at)s, %(finished_at)s, %(counts)s::jsonb
)
ON CONFLICT DO NOTHING
RETURNING id AS number"""
ADD_RESULTS: Final = """
INSERT INTO test_runner.run_results (run_id, position, content)
SELECT %s, position, content
FROM jsonb_array_elements(%s::jsonb) WITH ORDINALITY AS results (content, position)"""


class RunStore:
    """Reads and adds runs. A stored run never changes."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database
        self._summary = TypeAdapter(RunSummary)
        self._results = TypeAdapter(Sequence[RunResult])

    def find(self, filters: RunFilter) -> RunList:
        """Return one page of the runs that match, newest first."""
        parameters = {
            "site": filters.site,
            "environment": filters.environment,
            "limit": PAGE_SIZE,
            "offset": (filters.page - 1) * PAGE_SIZE,
        }
        [total] = self._database.rows(NumberRow, COUNT, parameters)
        rows = self._database.rows(JsonRow, FIND, parameters)
        return RunList(
            items=tuple(self._summary.validate_python(row.data) for row in rows),
            total=total.number,
            page=filters.page,
            page_size=PAGE_SIZE,
        )

    def read(self, run_id: int) -> Run:
        """Return one run with its results.

        Raises:
            RecordNotFoundError: If there is none.
        """
        rows = self._database.rows(JsonRow, READ, [run_id])
        if not rows:
            raise RecordNotFoundError(ServerMessage.NOT_FOUND)
        return TypeAdapter(Run).validate_python(rows[0].data)

    def latest(self, case_id: str) -> list[CaseResult]:
        """Return the last ten results of one test case, newest first."""
        rows = self._database.rows(JsonRow, LATEST, [case_id])
        return [TypeAdapter(CaseResult).validate_python(row.data) for row in rows]

    def add(self, run: RunContent) -> Run:
        """Save a run, with its failures first.

        Raises:
            RecordConflictError: If it is stored already.
        """
        results = [
            result for status in ResultStatus for result in run.results if result.status == status
        ]
        added = self._database.rows(
            NumberRow,
            ADD,
            {
                "site": run.site,
                "environment": run.environment,
                "commit": run.commit,
                "started_at": run.started_at,
                "finished_at": run.finished_at,
                "counts": json.dumps(Counter(result.status for result in results)),
            },
        )
        if not added:
            raise RecordConflictError(ServerMessage.RUN_EXISTS)
        content = self._results.dump_json(results).decode()
        self._database.execute(ADD_RESULTS, [added[0].number, content])
        return self.read(added[0].number)
