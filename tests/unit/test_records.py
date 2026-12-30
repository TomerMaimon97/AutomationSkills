"""Tests for saving test cases and bugs. They need a running database."""

from typing import Final, LiteralString

import pytest
from pydantic import TypeAdapter

from resources.messages import Check
from resources.names import SiteName
from resources.test_data.server import (
    BEYOND_THE_SERVER,
    BUG,
    CASE,
    NEW_TITLE,
    NOT_ALLOWED,
    TITLE,
)
from test_runner.server.storage.records import (
    RecordConflictError,
    RecordNotFoundError,
    RecordStore,
)
from test_runner.server.storage.schema import CHANGES, Schema
from test_runner.server.types.bugs_page import BugContent, BugFilter, BugSource, Severity
from test_runner.server.types.cases_page import Automation, CaseContent, CaseFilter, Level
from test_runner.server.types.record import Author, NumberRow, RecordKind, RecordUpdate
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.verifications.verify import Verify

CONTENT = TypeAdapter(CaseContent).validate_python(CASE)
CHANGED = TypeAdapter(CaseContent).validate_python({**CASE, "title": NEW_TITLE})
LINK: Final = "UPDATE test_runner.records SET linked_test = 'test' WHERE id = %s"
UNPROTECTED: Final = """
SELECT count(*) AS number FROM pg_class
WHERE relnamespace = 'test_runner'::regnamespace AND relkind = 'r' AND NOT relrowsecurity"""


@pytest.fixture
def cases(tables: PostgresDatabase) -> RecordStore[CaseContent]:
    """Return the stored test cases."""
    return RecordStore(tables, RecordKind.CASE, CaseContent)


def test_updating_the_tables_twice_changes_nothing(database: PostgresDatabase) -> None:
    """A second update of the tables finds nothing to do."""
    Schema(database).update()

    Verify.value(Schema(database).update()).equals(0)
    Verify.value(len(CHANGES)).differs_from(0)


@pytest.mark.parametrize("statement", BEYOND_THE_SERVER)
def test_the_servers_own_user_cannot_destroy_anything(
    tables: PostgresDatabase, statement: LiteralString
) -> None:
    """The database user of the server cannot delete records, or change history or tables."""
    with pytest.raises(Exception, match=NOT_ALLOWED):
        tables.execute(statement)


def test_every_table_is_closed_to_the_public_key(tables: PostgresDatabase) -> None:
    """Every table has row level security, so a browser key cannot read it."""
    Verify.value(tables.rows(NumberRow, UNPROTECTED), Check.PROTECTED_TABLES).equals([NumberRow(0)])


def test_a_new_case_is_saved_with_its_first_version(cases: RecordStore[CaseContent]) -> None:
    """A new case is saved as version 1, and its history starts with it."""
    created = cases.create(CONTENT, Author.OWNER)

    Verify.value(cases.read(created.id)).equals(created)
    Verify.value((created.content, created.version)).equals((CONTENT, 1))
    Verify.value([item.content for item in cases.history(created.id)]).equals([CONTENT])


def test_new_ids_skip_the_ones_that_are_taken(cases: RecordStore[CaseContent]) -> None:
    """A new case skips an ID that an import already used."""
    number = int(cases.create(CONTENT, Author.OWNER).id.removeprefix("TC-"))
    taken = f"TC-{number + 1:04}"
    cases.add(taken, CONTENT, Author.IMPORT)

    Verify.value(cases.create(CONTENT, Author.OWNER).id).equals(f"TC-{number + 2:04}")


def test_a_taken_id_is_not_overwritten(cases: RecordStore[CaseContent]) -> None:
    """Adding a case under a taken ID changes nothing."""
    created = cases.create(CONTENT, Author.OWNER)

    Verify.value(cases.add(created.id, CHANGED, Author.IMPORT)).equals(None)
    Verify.value(cases.read(created.id)).equals(created)


def test_an_old_version_can_be_restored(cases: RecordStore[CaseContent]) -> None:
    """Restoring an old version adds a new one, and the history keeps all three."""
    created = cases.create(CONTENT, Author.OWNER)
    cases.update(created.id, RecordUpdate(version=1, content=CHANGED), Author.CLAUDE)
    cases.update(created.id, RecordUpdate(version=2, content=CONTENT), Author.OWNER)

    history = [(item.version, item.content.title) for item in cases.history(created.id)]
    Verify.value(history, Check.HISTORY).equals([(3, TITLE), (2, NEW_TITLE), (1, TITLE)])


def test_a_change_based_on_an_old_version_is_refused(cases: RecordStore[CaseContent]) -> None:
    """A change is refused when someone else changed the case first."""
    created = cases.create(CONTENT, Author.OWNER)
    first = cases.update(created.id, RecordUpdate(version=1, content=CHANGED), Author.CLAUDE)

    with pytest.raises(RecordConflictError):
        cases.update(created.id, RecordUpdate(version=1, content=CONTENT), Author.OWNER)
    Verify.value(cases.read(created.id)).equals(first)


def test_unknown_ids_are_reported(cases: RecordStore[CaseContent]) -> None:
    """Reading or changing an unknown ID is reported."""
    with pytest.raises(RecordNotFoundError):
        cases.read("TC-UNKNOWN")
    with pytest.raises(RecordNotFoundError):
        cases.update("TC-UNKNOWN", RecordUpdate(version=1, content=CONTENT), Author.OWNER)


def test_filters_keep_only_what_matches(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    """Each filter returns exactly the cases that match it, and archived ones only on request."""
    # Three cases that differ in every filter: automated, manual and archived.
    automated = cases.create(CONTENT, Author.OWNER).id
    tables.execute(LINK, [automated])
    other = {**CASE, "level": Level.UI, "tags": [], "title": NEW_TITLE}
    manual = cases.create(TypeAdapter(CaseContent).validate_python(other), Author.OWNER).id
    archived = {**CASE, "archived": True}
    hidden = cases.create(TypeAdapter(CaseContent).validate_python(archived), Author.OWNER).id

    expected = {
        CaseFilter(page_name="made-up"): [automated, manual],
        CaseFilter(page_name="made-up", site=SiteName.SAUCEDEMO): [],
        CaseFilter(page_name="made-up", level=Level.UI): [manual],
        CaseFilter(page_name="made-up", tag="smoke"): [automated],
        CaseFilter(page_name="made-up", automation=Automation.AUTOMATED): [automated],
        CaseFilter(page_name="made-up", automation=Automation.NOT_AUTOMATED): [manual],
        CaseFilter(page_name="made-up", search="EVERY"): [manual],
        CaseFilter(page_name="made-up", search=manual.lower()): [manual],
        CaseFilter(page_name="made-up", archived=True): [hidden],
        CaseFilter(page_name="made-up", page=2): [],
    }
    for filters, ids in expected.items():
        found = cases.find(filters.as_search())
        Verify.value([item.id for item in found.items], str(filters)).equals(ids)


def test_bugs_are_kept_apart_and_found_by_test_case(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    """A bug is no test case, and is found by its test case, severity and source."""
    bugs = RecordStore(tables, RecordKind.BUG, BugContent)
    bug = bugs.create(TypeAdapter(BugContent).validate_python(BUG), Author.OWNER)

    with pytest.raises(RecordNotFoundError):
        cases.read(bug.id)

    match = BugFilter(
        page_name="made-up", test_case="TC-0001", severity=Severity.HIGH, source=BugSource.API
    )
    Verify.items(bugs.find(match.as_search()).items).includes(bug)

    for other in (
        BugFilter(page_name="made-up", test_case="TC-0002"),
        BugFilter(page_name="made-up", source=BugSource.UI),
    ):
        Verify.value(bugs.find(other.as_search()).total).equals(0)
