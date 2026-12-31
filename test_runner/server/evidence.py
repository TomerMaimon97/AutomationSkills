"""Collects what the AI assistant may use for an answer. All of it is public on the site."""

import json
import re
from collections.abc import Iterable, Iterator
from typing import Final, LiteralString

from pydantic import TypeAdapter

from resources.assistant import ABOUT_SITE
from resources.messages import ServerMessage
from test_runner.server.storage.dashboard import DashboardStore
from test_runner.server.storage.records import RecordNotFoundError
from test_runner.server.storage.runs import RunStore
from test_runner.server.types.assistant import AssistantQuestion, TextRow, Topic
from test_runner.server.types.dashboard_page import PageSummary
from test_runner.server.types.record import JsonRow
from test_runner.server.types.runs_page import ResultStatus, Run, RunFilter, RunResult, RunSummary
from utilities.integrations.postgres_utils.postgres_database import Parameters, PostgresDatabase
from utilities.types.json import Json

RECORD_ID: Final = re.compile(r"\b(?:TC-\d+|BUG-\d+|[A-Z][A-Z0-9]*-DEFECT-\d+)\b")
RECORDS: Final = """
SELECT jsonb_build_object('id', id, 'kind', kind, 'linked_test', linked_test) || content AS data
FROM test_runner.records WHERE id = ANY(%s) ORDER BY id"""
EXISTING: Final = "SELECT id AS text FROM test_runner.records WHERE id = ANY(%s)"
BUGS_OF_CASES: Final = """
SELECT content || jsonb_build_object('id', id) AS data
FROM test_runner.records
WHERE kind = 'bug' AND (id = ANY(%(bugs)s) OR content->'test_cases' ?| %(cases)s)
ORDER BY id LIMIT 20"""
OPEN_BUGS: Final = """
SELECT jsonb_build_object(
    'id', id, 'title', content->'title', 'site', content->'site', 'page', content->'page',
    'severity', content->'severity', 'source', content->'source'
) AS data
FROM test_runner.records
WHERE kind = 'bug' AND content->>'archived' = 'false' AND content->>'status' <> 'fixed'
ORDER BY id LIMIT 100"""
PREVIOUS: Final = """
SELECT to_jsonb(runs) AS data FROM test_runner.runs
WHERE site = %s AND environment = %s AND started_at < %s ORDER BY started_at DESC LIMIT 1"""
# Limits on what one question can cost.
MOST_RESULTS: Final = 30
MOST_RUNS: Final = 10
MOST_NAMED: Final = 5
LONGEST_TEXT: Final = 700
LONGEST_DATA: Final = 40_000
FAILED: Final = frozenset({ResultStatus.FAILED, ResultStatus.BROKEN})


class EvidenceCollector:
    """Chooses the data for each kind of question, and keeps it short."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database
        self._runs = RunStore(database)

    def collect(self, question: AssistantQuestion) -> str:
        """Return the data as JSON.

        Raises:
            RecordNotFoundError: If the run or the test does not exist.
        """
        data: dict[str, Json] = {}
        run = self._runs.read(question.run_id) if question.run_id else None
        if run is not None and question.result is not None:
            data = self._one_result(run, question.result)
        elif run is not None:
            data = self._whole_run(run)
            if question.topic is Topic.RUN_CHANGES:
                data["changes_since_previous_run"] = self._changes(run)
        if question.topic is Topic.QUESTION:
            data |= self._overview(question)
        short = {key: self._short(value) for key, value in data.items()}
        return self._fitted(short)

    def records_in(self, text: str) -> tuple[str, ...]:
        """Return the cases and bugs that a text names and that exist, in its order."""
        named = list(dict.fromkeys(RECORD_ID.findall(text)))
        existing = {row.text for row in self._database.rows(TextRow, EXISTING, [named])}
        return tuple(name for name in named if name in existing)

    def _one_result(self, run: Run, number: int) -> dict[str, Json]:
        if number > len(run.results):
            raise RecordNotFoundError(ServerMessage.NOT_FOUND)
        result = run.results[number - 1]
        cases = [result.case_id] if result.case_id else []
        latest: list[Json] = [
            {"started_at": str(item.run.started_at), "environment": item.run.environment,
             "commit": item.run.commit, "status": item.status}
            for case in cases for item in self._runs.latest(case)
        ]  # fmt: skip
        return {
            "run": self._summary(run),
            "result": self._result(result, with_steps=True),
            "latest_results_of_this_test": latest,
            "test_case": self._rows(RECORDS, [cases]),
            "recorded_bugs": self._bugs([result]),
        }

    def _whole_run(self, run: Run) -> dict[str, Json]:
        failures = [result for result in run.results if result.status is not ResultStatus.PASSED]
        return {
            "run": self._summary(run),
            "results_that_did_not_pass": [self._result(item) for item in failures[:MOST_RESULTS]],
            "left_out": max(0, len(failures) - MOST_RESULTS),
            "recorded_bugs": self._bugs(failures[:MOST_RESULTS]),
        }

    def _changes(self, run: Run) -> Json:
        """Compare by code, because a model may miscount."""
        rows = self._database.rows(JsonRow, PREVIOUS, [run.site, run.environment, run.started_at])
        if not rows:
            return None
        [found] = [TypeAdapter(dict[str, Json]).validate_python(row.data) for row in rows]
        previous = self._runs.read(int(str(found["id"])))
        before = {(item.test, item.parameters): item.status for item in previous.results}
        now = {(item.test, item.parameters): item for item in run.results}
        return {
            "previous_run": self._summary(previous),
            "newly_failing": self._listed(
                item for key, item in now.items()
                if item.status in FAILED and before.get(key) not in FAILED
            ),
            "still_failing": self._listed(
                item for key, item in now.items()
                if item.status in FAILED and before.get(key) in FAILED
            ),
            "fixed": self._listed(
                item for key, item in now.items()
                if item.status is ResultStatus.PASSED and before.get(key) in FAILED
            ),
            "tests_not_in_the_previous_run": len(now.keys() - before.keys()),
            "tests_no_longer_run": len(before.keys() - now.keys()),
        }  # fmt: skip

    def _overview(self, question: AssistantQuestion) -> dict[str, Json]:
        runs = self._runs.find(RunFilter())
        pages = DashboardStore(self._database).pages()
        named = list(dict.fromkeys(RECORD_ID.findall(question.text)))[:MOST_NAMED]
        records = [question.record_id, *named] if question.record_id else named
        newest = None if question.run_id or not runs.items else self._runs.read(runs.items[0].id)
        return {
            "about_this_website": dict(ABOUT_SITE),
            "totals": {**self._totals(pages), "stored_runs": runs.total},
            "last_run": self._whole_run(newest) if newest else None,
            "newest_runs": [
                {"id": run.id, "site": run.site, "environment": run.environment,
                 "started_at": str(run.started_at), "counts": self._counts(run)}
                for run in runs.items[:MOST_RUNS]
            ],
            "records_in_question": self._rows(RECORDS, [records]),
            "open_bugs": self._rows(OPEN_BUGS),
            "cases_and_bugs_per_page": [
                {"site": page.site, "page": page.page, "test_cases": page.cases,
                 "automated": page.automated, "open_bugs": page.open_bugs}
                for page in pages
            ],
        }  # fmt: skip

    def _bugs(self, results: list[RunResult]) -> Json:
        return self._rows(
            BUGS_OF_CASES,
            {
                "bugs": [item.bug_id for item in results if item.bug_id],
                "cases": [item.case_id for item in results if item.case_id],
            },
        )

    def _rows(self, query: LiteralString, parameters: Parameters = ()) -> Json:
        rows = self._database.rows(JsonRow, query, parameters)
        return [TypeAdapter(dict[str, Json]).validate_python(row.data) for row in rows]

    def _listed(self, results: Iterable[RunResult]) -> Json:
        return [self._result(result) for result in list(results)[:MOST_RESULTS]]

    @classmethod
    def _totals(cls, pages: list[PageSummary]) -> dict[str, Json]:
        """Add up by code, because a model may miscount."""
        sites = dict.fromkeys(page.site for page in pages)
        return {
            "all_sites": cls._sum(pages),
            "by_site": {
                str(site): cls._sum([page for page in pages if page.site == site]) for site in sites
            },
        }

    @staticmethod
    def _sum(pages: list[PageSummary]) -> Json:
        return {
            "test_cases": sum(page.cases for page in pages),
            "automated": sum(page.automated for page in pages),
            "open_bugs": sum(page.open_bugs for page in pages),
        }

    @staticmethod
    def _counts(run: RunSummary) -> Json:
        return {str(status): count for status, count in run.counts.items()}

    @staticmethod
    def _summary(run: Run) -> Json:
        return {
            "id": run.id,
            "site": run.site,
            "environment": run.environment,
            "commit": run.commit,
            "started_at": str(run.started_at),
            "counts": EvidenceCollector._counts(run),
        }

    @staticmethod
    def _result(result: RunResult, *, with_steps: bool = False) -> dict[str, Json]:
        steps: list[Json] = [f"{step.name}: {step.status}" for step in result.steps]
        return {
            "test": result.test,
            "status": result.status,
            "case_id": result.case_id,
            "bug_id": result.bug_id,
            "message": result.message,
            **({"steps": steps} if with_steps else {}),
        }

    @classmethod
    def _short(cls, data: Json) -> Json:
        """Cut long texts and leave out empty values."""
        if isinstance(data, str):
            return data[:LONGEST_TEXT]
        if isinstance(data, list):
            return [cls._short(item) for item in data]
        if isinstance(data, dict):
            return {
                key: cls._short(value) for key, value in data.items() if value not in ("", None)
            }
        return data

    @classmethod
    def _fitted(cls, data: dict[str, Json]) -> str:
        """Write the data as JSON, and halve its longest list until it is short enough."""
        while len(text := json.dumps(data, ensure_ascii=False)) > LONGEST_DATA:
            lists = list(cls._lists(data))
            lengths = [len(json.dumps(items)) for items in lists]
            longest = lists[lengths.index(max(lengths))]
            del longest[len(longest) // 2 :]
            data["shortened"] = True
        return text

    @classmethod
    def _lists(cls, data: Json) -> Iterator[list[Json]]:
        """Find every list that still holds something."""
        if isinstance(data, list) and data:
            yield data
        inner = data.values() if isinstance(data, dict) else data if isinstance(data, list) else ()
        for item in inner:
            yield from cls._lists(item)
