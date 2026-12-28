"""The addresses behind the runs pages."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path

from resources.names import ServerPath
from test_runner.server.access import Cached, Database, UploaderOnly
from test_runner.server.storage.runs import RunStore
from test_runner.server.types.runs_page import CaseResult, Run, RunContent, RunFilter, RunList
from test_runner.server.types.text import Identifier

router = APIRouter()

# The largest number that the database can hold as an ID.
RunId = Annotated[int, Path(ge=1, le=2_147_483_647)]


def run_store(database: Database) -> RunStore:
    """Return the stored runs."""
    return RunStore(database)


Runs = Annotated[RunStore, Depends(run_store)]


@router.get(ServerPath.RUNS, dependencies=[Cached])
def find_runs(filters: Annotated[RunFilter, Depends()], runs: Runs) -> RunList:
    """Return one page of the runs that match."""
    return runs.find(filters)


@router.get(ServerPath.RUN, dependencies=[Cached])
def read_run(run_id: RunId, runs: Runs) -> Run:
    """Return one run with its results."""
    return runs.read(run_id)


@router.get(ServerPath.CASE_RESULTS, dependencies=[Cached])
def read_case_results(record_id: Identifier, runs: Runs) -> list[CaseResult]:
    """Return the latest results of one test case."""
    return runs.latest(record_id)


@router.post(ServerPath.RUNS, status_code=201, dependencies=[UploaderOnly])
def add_run(run: RunContent, runs: Runs) -> Run:
    """Save a finished run."""
    return runs.add(run)
