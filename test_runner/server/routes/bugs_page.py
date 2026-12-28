"""The addresses behind the bugs pages."""

from typing import Annotated

from fastapi import APIRouter, Depends

from resources.names import ServerPath
from test_runner.server.access import Cached, ChangeAuthor, Counted, Database
from test_runner.server.storage.records import RecordStore
from test_runner.server.types.bugs_page import BugContent, BugFilter
from test_runner.server.types.record import (
    Record,
    RecordKind,
    RecordList,
    RecordUpdate,
    Revision,
)
from test_runner.server.types.text import Identifier

router = APIRouter()


def bug_store(database: Database) -> RecordStore[BugContent]:
    """Return the stored bugs."""
    return RecordStore(database, RecordKind.BUG, BugContent)


Bugs = Annotated[RecordStore[BugContent], Depends(bug_store)]


@router.get(ServerPath.BUGS, dependencies=[Cached])
def find_bugs(filters: Annotated[BugFilter, Depends()], bugs: Bugs) -> RecordList[BugContent]:
    """Return one page of the bugs that match."""
    return bugs.find(filters.as_search())


@router.get(ServerPath.BUG, dependencies=[Cached])
def read_bug(record_id: Identifier, bugs: Bugs) -> Record[BugContent]:
    """Return one bug."""
    return bugs.read(record_id)


@router.get(ServerPath.BUG_HISTORY, dependencies=[Cached])
def read_bug_history(record_id: Identifier, bugs: Bugs) -> list[Revision[BugContent]]:
    """Return the versions of one bug, newest first."""
    return bugs.history(record_id)


@router.post(ServerPath.BUGS, status_code=201, dependencies=[Counted])
def create_bug(content: BugContent, bugs: Bugs, who: ChangeAuthor) -> Record[BugContent]:
    """Save a new bug, and give it an ID."""
    return bugs.create(content, who)


@router.put(ServerPath.BUG, dependencies=[Counted])
def update_bug(
    record_id: Identifier, update: RecordUpdate[BugContent], bugs: Bugs, who: ChangeAuthor
) -> Record[BugContent]:
    """Replace the content of one bug. This also archives it and undoes changes."""
    return bugs.update(record_id, update, who)
