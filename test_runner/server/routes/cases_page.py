"""The addresses behind the cases pages."""

from typing import Annotated

from fastapi import APIRouter, Depends

from resources.names import ServerPath
from test_runner.server.access import Cached, ChangeAuthor, Counted, Database
from test_runner.server.storage.records import RecordStore
from test_runner.server.types.cases_page import CaseContent, CaseFilter
from test_runner.server.types.record import (
    Record,
    RecordKind,
    RecordList,
    RecordUpdate,
    Revision,
)
from test_runner.server.types.text import Identifier

router = APIRouter()


def case_store(database: Database) -> RecordStore[CaseContent]:
    """Return the stored cases."""
    return RecordStore(database, RecordKind.CASE, CaseContent)


Cases = Annotated[RecordStore[CaseContent], Depends(case_store)]


@router.get(ServerPath.CASES, dependencies=[Cached])
def find_cases(filters: Annotated[CaseFilter, Depends()], cases: Cases) -> RecordList[CaseContent]:
    """Return one page of the cases that match."""
    return cases.find(filters.as_search())


@router.get(ServerPath.CASE, dependencies=[Cached])
def read_case(record_id: Identifier, cases: Cases) -> Record[CaseContent]:
    """Return one test case."""
    return cases.read(record_id)


@router.get(ServerPath.CASE_HISTORY, dependencies=[Cached])
def read_case_history(record_id: Identifier, cases: Cases) -> list[Revision[CaseContent]]:
    """Return the versions of one test case, newest first."""
    return cases.history(record_id)


@router.post(ServerPath.CASES, status_code=201, dependencies=[Counted])
def create_case(content: CaseContent, cases: Cases, who: ChangeAuthor) -> Record[CaseContent]:
    """Save a new test case, and give it an ID."""
    return cases.create(content, who)


@router.put(ServerPath.CASE, dependencies=[Counted])
def update_case(
    record_id: Identifier, update: RecordUpdate[CaseContent], cases: Cases, who: ChangeAuthor
) -> Record[CaseContent]:
    """Replace the content of one test case. This also archives it and undoes changes."""
    return cases.update(record_id, update, who)
