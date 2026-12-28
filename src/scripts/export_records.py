"""Copy the test cases and bugs of the database to the starting data, to keep them in Git."""

import os
import sys

from resources.messages import ScriptMessage, ServerMessage
from resources.names import EnvironmentVariable
from src.scripts.starting_data import StartingData
from test_runner.server.storage.records import RecordStore
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent
from test_runner.server.types.record import RecordKind
from test_runner.server.types.starting_records import StartingRecords
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


class RecordExporter:
    """Collects every record of the database, including archived ones."""

    def __init__(self, database: PostgresDatabase) -> None:
        self._cases = RecordStore(database, RecordKind.CASE, CaseContent)
        self._bugs = RecordStore(database, RecordKind.BUG, BugContent)

    def run(self) -> StartingRecords:
        """Return the current version of every record."""
        return StartingRecords(cases=self._cases.contents(), bugs=self._bugs.contents())


if __name__ == "__main__":
    address = os.environ.get(EnvironmentVariable.DATABASE_URL)
    if not address:
        sys.exit(ServerMessage.MISSING.format(name=EnvironmentVariable.DATABASE_URL))
    with PostgresDatabase(address) as connection:
        records = RecordExporter(connection).run()
    StartingData().write(records)
    print(ScriptMessage.EXPORTED.format(count=len(records.cases) + len(records.bugs)))
