"""Tests for moving test cases and bugs between the starting data and the database."""

from dataclasses import replace
from pathlib import Path

import pytest

from resources.messages import Check
from resources.names import ENCODING, Defect
from resources.test_data.server import NEW_TITLE
from resources.test_data.starting_data import (
    BUGS,
    CASES,
    FILE_NAME,
    FIRST_BUG,
    FIRST_CASE,
    LINKED_TEST,
    RECORDS,
    SECOND_CASE,
    UNKNOWN_FIELD,
)
from src.scripts.case_scanner import CaseScanner
from src.scripts.export_records import RecordExporter
from src.scripts.import_records import RecordImporter
from src.scripts.starting_data import StartingData
from test_runner.server.storage.records import PAGE_SIZE, RecordStore
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent
from test_runner.server.types.record import Author, RecordKind, RecordUpdate
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.verifications.verify import Verify


@pytest.fixture
def cases(tables: PostgresDatabase) -> RecordStore[CaseContent]:
    """Return the stored test cases."""
    return RecordStore(tables, RecordKind.CASE, CaseContent)


def test_a_written_file_is_read_back_the_same(tmp_path: Path) -> None:
    """Records that are written to a file and read again are unchanged."""
    data = StartingData(tmp_path / FILE_NAME)
    data.write(RECORDS)
    Verify.value(data.read()).equals(RECORDS)


def test_a_file_with_an_unknown_field_is_refused(tmp_path: Path) -> None:
    """A field that does not exist is refused by name, and not ignored."""
    path = tmp_path / FILE_NAME
    path.write_text(UNKNOWN_FIELD, encoding=ENCODING)
    with pytest.raises(ValueError, match="owner"):
        StartingData(path).read()


def test_the_projects_starting_data_is_in_its_exported_form(tmp_path: Path) -> None:
    """The starting data in Git looks exactly as an export writes it."""
    project = StartingData()
    copy = tmp_path / FILE_NAME
    StartingData(copy).write(project.read())
    Verify.value(copy.read_text(encoding=ENCODING)).equals(
        project.path.read_text(encoding=ENCODING)
    )


def test_every_automated_case_is_in_the_starting_data() -> None:
    """Every test case ID that a test uses is in the starting data."""
    Verify.value(set(CaseScanner().tests())).differs_from(set())
    Verify.value(
        set(CaseScanner().tests()) - set(StartingData().read().cases), Check.UNKNOWN_CASES
    ).equals(set())


def test_every_known_defect_is_in_the_starting_data() -> None:
    """Every known defect that a test names is in the starting data."""
    Verify.value(set(Defect) - set(StartingData().read().bugs), Check.UNDOCUMENTED_DEFECTS).equals(
        set()
    )


def test_importing_again_keeps_an_edit(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    """A second import adds nothing, and does not overwrite what someone edited.

    Flow: import, edit a case, then import again and read the case and a bug.
    """
    importer = RecordImporter(tables, RECORDS, {FIRST_CASE: LINKED_TEST})
    Verify.value(importer.run()).equals(len(CASES) + len(BUGS))

    edited = replace(CASES[FIRST_CASE], title=NEW_TITLE)
    cases.update(FIRST_CASE, RecordUpdate(version=1, content=edited), Author.OWNER)

    Verify.value(importer.run()).equals(0)
    Verify.value(cases.read(FIRST_CASE).content).equals(edited)
    bugs = RecordStore(tables, RecordKind.BUG, BugContent)
    Verify.value(bugs.read(FIRST_BUG).content).equals(BUGS[FIRST_BUG])


def test_only_cases_with_a_test_are_linked(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    """A case is linked to its test, and loses the link when the test is gone."""
    RecordImporter(tables, RECORDS, {FIRST_CASE: LINKED_TEST}).run()
    Verify.value(cases.read(FIRST_CASE).linked_test).equals(LINKED_TEST)
    Verify.value(cases.read(SECOND_CASE).linked_test).equals(None)

    # The label must also go when the test is removed.
    RecordImporter(tables, RECORDS, {}).run()
    Verify.value(cases.read(FIRST_CASE).linked_test).equals(None)


def test_an_export_holds_every_record_and_its_edits(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    """An export holds every record with its latest changes, however many there are.

    Flow: import records, archive one, add more than fit on a page, then export them all.
    """
    before = len(RecordExporter(tables).run().cases)
    RecordImporter(tables, RECORDS, {}).run()
    archived = replace(CASES[FIRST_CASE], archived=True)
    cases.update(FIRST_CASE, RecordUpdate(version=1, content=archived), Author.OWNER)
    # More than one page, so that nothing is cut off.
    for _ in range(PAGE_SIZE):
        cases.create(CASES[SECOND_CASE], Author.OWNER)

    exported = RecordExporter(tables).run()

    Verify.value(exported.cases[FIRST_CASE]).equals(archived)
    Verify.value(exported.bugs[FIRST_BUG]).equals(BUGS[FIRST_BUG])
    Verify.value(len(exported.cases)).equals(before + len(CASES) + PAGE_SIZE)
