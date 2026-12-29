"""Tests for the numbers of the dashboard on the Test Runner server. They need a database."""

import pytest
from pydantic import TypeAdapter

from resources.names import ServerPath, SiteName
from resources.test_data.server import BUG, CASE
from test_runner.server.storage.records import RecordStore
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent
from test_runner.server.types.dashboard_page import PageSummary
from test_runner.server.types.record import Author, RecordKind
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.json import Json
from utilities.types.server import ServerRequest
from utilities.verifications.verify import Verify

CHANGES: tuple[dict[str, Json], ...] = ({}, {}, {"site": "saucedemo"}, {"archived": True})
READ = ServerRequest(method="GET", path=ServerPath.DASHBOARD)


@pytest.fixture
def records(tables: PostgresDatabase) -> None:
    """Store cases and bugs of two sites, one of each archived, and one automated case."""
    cases = RecordStore(tables, RecordKind.CASE, CaseContent)
    bugs = RecordStore(tables, RecordKind.BUG, BugContent)
    case, bug = TypeAdapter(CaseContent), TypeAdapter(BugContent)
    for number, fields in enumerate(CHANGES, start=1):
        cases.add(f"TC-000{number}", case.validate_python({**CASE, **fields}), Author.OWNER)
    statuses = ("open", "in_progress", "fixed", "wont_fix")
    for number, status in enumerate(statuses, start=1):
        content = bug.validate_python({**BUG, "status": status})
        bugs.add(f"BUG-000{number}", content, Author.OWNER)
    bugs.add("BUG-0005", bug.validate_python({**BUG, "archived": True}), Author.OWNER)
    cases.link_tests({"TC-0001": "tests/api/test_made_up.py::test_made_up"})


@pytest.mark.usefixtures("records")
def test_the_dashboard_counts_what_is_not_archived(server: ServerClient) -> None:
    """The dashboard counts cases, automated cases and open bugs per page, without archived ones."""
    pages = Verify.response(server.send(READ)).has_status(200).fits_each(PageSummary)

    Verify.value(pages).equals(
        [
            PageSummary(site=SiteName.SAUCEDEMO, page="made-up", cases=1, automated=0, open_bugs=0),
            PageSummary(site=SiteName.TOOLSHOP, page="made-up", cases=2, automated=1, open_bugs=2),
        ]
    )


def test_an_empty_dashboard_has_no_pages(server: ServerClient) -> None:
    """Without any records, the dashboard is empty and does not fail."""
    Verify.value(server.send(READ).json()).equals([])
