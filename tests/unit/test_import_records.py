"""Tests for importing test cases and bugs from the project's documents."""

from dataclasses import replace

import pytest

from resources.messages import Check
from resources.test_data.documents import (
    BUGS,
    CASES,
    FIRST_BUG,
    FIRST_CASE,
    LINKED_TEST,
    PLANS,
    REQUIREMENTS,
    SECOND_CASE,
)
from resources.test_data.server import NEW_TITLE
from scripts.case_scanner import CaseScanner
from scripts.import_records import DocumentReader, RecordImporter
from test_runner.server.storage.records import RecordStore
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent
from test_runner.server.types.record import Author, RecordKind, RecordUpdate
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.verifications import ItemsVerifier, ValueVerifier

DOCUMENTS = DocumentReader(PLANS, REQUIREMENTS)


@pytest.fixture
def cases(tables: PostgresDatabase) -> RecordStore[CaseContent]:
    """Return the stored test cases."""
    return RecordStore(tables, RecordKind.CASE, CaseContent)


def test_test_plans_become_cases() -> None:
    ValueVerifier(DOCUMENTS.cases()).equals(CASES)


def test_known_defects_become_bugs_that_name_their_cases() -> None:
    ValueVerifier(DOCUMENTS.bugs()).equals(BUGS)


def test_every_planned_case_and_defect_of_the_project_is_read() -> None:
    documents = DocumentReader()
    automated = CaseScanner().tests()

    ValueVerifier(set(automated) - set(documents.cases()), Check.PLANNED_CASES).equals(set())
    ValueVerifier(len(documents.bugs())).equals(documents.count_defects())
    ItemsVerifier(documents.bugs()).includes("HOME-DEFECT-01")


def test_importing_again_keeps_an_edit(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    importer = RecordImporter(tables, DOCUMENTS, {FIRST_CASE: LINKED_TEST})
    ValueVerifier(importer.run()).equals(len(CASES) + len(BUGS))
    edited = replace(CASES[FIRST_CASE], title=NEW_TITLE)
    cases.update(FIRST_CASE, RecordUpdate(version=1, content=edited), Author.OWNER)

    ValueVerifier(importer.run()).equals(0)
    ValueVerifier(cases.read(FIRST_CASE).content).equals(edited)
    bugs = RecordStore(tables, RecordKind.BUG, BugContent)
    ValueVerifier(bugs.read(FIRST_BUG).content).equals(BUGS[FIRST_BUG])


def test_only_cases_with_a_test_are_linked(
    tables: PostgresDatabase, cases: RecordStore[CaseContent]
) -> None:
    RecordImporter(tables, DOCUMENTS, {FIRST_CASE: LINKED_TEST}).run()
    ValueVerifier(cases.read(FIRST_CASE).linked_test).equals(LINKED_TEST)
    ValueVerifier(cases.read(SECOND_CASE).linked_test).equals(None)

    # The label must also go when the test is removed.
    RecordImporter(tables, DOCUMENTS, {}).run()
    ValueVerifier(cases.read(FIRST_CASE).linked_test).equals(None)
