"""Add the starting data to the Test Runner database.

Run it again at any time: it adds what is missing, never changes what is there, and
corrects which cases are automated.
"""

import os
import sys
from collections.abc import Mapping

from resources.messages import ScriptMessage, ServerMessage
from resources.names import EnvironmentVariable
from src.scripts.case_scanner import CaseScanner
from src.scripts.starting_data import StartingData
from test_runner.server.storage.records import RecordStore
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent
from test_runner.server.types.record import Author, RecordKind
from test_runner.server.types.starting_records import StartingRecords
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


class RecordImporter:
    """Adds test cases and bugs to the database."""

    def __init__(
        self, database: PostgresDatabase, records: StartingRecords, tests: Mapping[str, str]
    ) -> None:
        self._cases = RecordStore(database, RecordKind.CASE, CaseContent)
        self._bugs = RecordStore(database, RecordKind.BUG, BugContent)
        self._records = records
        self._tests = tests

    def run(self) -> int:
        """Add what is missing, link the tests, and return how many records are new."""
        added = [
            self._cases.add(case_id, case, Author.IMPORT)
            for case_id, case in self._records.cases.items()
        ]
        new_bugs = [
            self._bugs.add(bug_id, bug, Author.IMPORT) for bug_id, bug in self._records.bugs.items()
        ]
        self._cases.link_tests(self._tests)
        return sum(record is not None for record in (*added, *new_bugs))


if __name__ == "__main__":
    address = os.environ.get(EnvironmentVariable.DATABASE_URL)
    if not address:
        sys.exit(ServerMessage.MISSING.format(name=EnvironmentVariable.DATABASE_URL))
    with PostgresDatabase(address) as connection:
        count = RecordImporter(connection, StartingData().read(), CaseScanner().tests()).run()
        print(ScriptMessage.IMPORTED.format(count=count))
