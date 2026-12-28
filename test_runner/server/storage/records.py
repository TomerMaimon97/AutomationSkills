"""Stores records and every version of them."""

import json
from collections.abc import Mapping
from typing import Final, LiteralString

from pydantic import TypeAdapter

from resources.messages import ServerMessage
from test_runner.server.types.record import (
    Author,
    IdRow,
    JsonRow,
    NumberRow,
    Record,
    RecordKind,
    RecordList,
    RecordSearch,
    RecordUpdate,
    Revision,
)
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

PAGE_SIZE: Final = 50
NEW_IDS: Final[Mapping[RecordKind, LiteralString]] = {
    RecordKind.CASE: """
        SELECT 'TC-' || lpad(number::text, greatest(4, length(number::text)), '0') AS id
        FROM nextval('test_runner.case_number') AS number""",
    RecordKind.BUG: """
        SELECT 'BUG-' || lpad(number::text, greatest(4, length(number::text)), '0') AS id
        FROM nextval('test_runner.bug_number') AS number""",
}
# strpos treats the text as plain text, unlike LIKE, where % and _ have a meaning.
MATCHES: Final = """
FROM test_runner.records
WHERE kind = %(kind)s
    AND content @> %(match)s::jsonb
    AND (%(automated)s::boolean IS NULL OR (linked_test IS NOT NULL) = %(automated)s)
    AND strpos(lower(id || ' ' || (content->>'title')), lower(%(text)s)) > 0"""
COUNT: Final = "SELECT count(*) AS number" + MATCHES
FIND: Final = (
    "SELECT to_jsonb(records) AS data" + MATCHES + " ORDER BY id LIMIT %(limit)s OFFSET %(offset)s"
)
ALL: Final = """
SELECT to_jsonb(records) AS data FROM test_runner.records WHERE kind = %s ORDER BY id"""
READ: Final = """
SELECT to_jsonb(records) AS data FROM test_runner.records WHERE kind = %s AND id = %s"""
HISTORY: Final = """
SELECT to_jsonb(versions) AS data
FROM test_runner.record_versions AS versions
JOIN test_runner.records ON records.id = versions.record_id
WHERE records.kind = %s AND records.id = %s
ORDER BY versions.version DESC LIMIT 100"""
ADD: Final = """
INSERT INTO test_runner.records (id, kind, content, created_by, updated_by)
VALUES (%(id)s, %(kind)s, %(content)s::jsonb, %(author)s, %(author)s)
ON CONFLICT (id) DO NOTHING
RETURNING to_jsonb(records) AS data"""
CHANGE: Final = """
UPDATE test_runner.records
SET content = %(content)s::jsonb, version = version + 1,
    updated_at = now(), updated_by = %(author)s
WHERE kind = %(kind)s AND id = %(id)s AND version = %(version)s
RETURNING to_jsonb(records) AS data"""
LINK_TESTS: Final = """
UPDATE test_runner.records SET linked_test = %(tests)s::jsonb ->> id
WHERE kind = 'case' AND linked_test IS DISTINCT FROM %(tests)s::jsonb ->> id"""
KEEP_VERSION: Final = """
INSERT INTO test_runner.record_versions (record_id, version, content, author)
SELECT id, version, content, updated_by FROM test_runner.records WHERE id = %s"""


class RecordNotFoundError(LookupError):
    """No record has this ID."""


class RecordConflictError(Exception):
    """Someone else changed the record first."""


class RecordStore[Content]:
    """Reads and writes the records of one kind.

    Example:
        cases = RecordStore(database, RecordKind.CASE, CaseContent)
    """

    def __init__(
        self, database: PostgresDatabase, kind: RecordKind, content: type[Content]
    ) -> None:
        self._database = database
        self._kind = kind
        self._content = TypeAdapter(content)
        self._record = TypeAdapter(Record[content])  # type: ignore[valid-type]
        self._revision = TypeAdapter(Revision[content])  # type: ignore[valid-type]

    def find(self, search: RecordSearch) -> RecordList[Content]:
        """Return one page of the records that match."""
        parameters = {
            "kind": self._kind,
            "match": json.dumps(search.match),
            "automated": search.automated,
            "text": search.text,
            "limit": PAGE_SIZE,
            "offset": (search.page - 1) * PAGE_SIZE,
        }
        [total] = self._database.rows(NumberRow, COUNT, parameters)
        rows = self._database.rows(JsonRow, FIND, parameters)
        return RecordList(
            items=tuple(self._record.validate_python(row.data) for row in rows),
            total=total.number,
            page=search.page,
            page_size=PAGE_SIZE,
        )

    def contents(self) -> dict[str, Content]:
        """Return the content of every record, by ID, including archived ones."""
        rows = self._database.rows(JsonRow, ALL, [self._kind])
        records = [self._record.validate_python(row.data) for row in rows]
        return {record.id: record.content for record in records}

    def read(self, record_id: str) -> Record[Content]:
        """Return one record.

        Raises:
            RecordNotFoundError: If there is none.
        """
        rows = self._database.rows(JsonRow, READ, [self._kind, record_id])
        if not rows:
            raise RecordNotFoundError(ServerMessage.NOT_FOUND)
        return self._record.validate_python(rows[0].data)

    def history(self, record_id: str) -> list[Revision[Content]]:
        """Return the last hundred versions, newest first.

        Raises:
            RecordNotFoundError: If there is no such record.
        """
        rows = self._database.rows(JsonRow, HISTORY, [self._kind, record_id])
        if not rows:
            raise RecordNotFoundError(ServerMessage.NOT_FOUND)
        return [self._revision.validate_python(row.data) for row in rows]

    def create(self, content: Content, author: Author) -> Record[Content]:
        """Save a new record under the next free ID."""
        while True:
            [new] = self._database.rows(IdRow, NEW_IDS[self._kind])
            # An imported record may already have this ID.
            record = self.add(new.id, content, author)
            if record is not None:
                return record

    def add(self, record_id: str, content: Content, author: Author) -> Record[Content] | None:
        """Save a new record under a known ID. Return nothing if the ID is taken."""
        rows = self._database.rows(
            JsonRow,
            ADD,
            {
                "id": record_id,
                "kind": self._kind,
                "content": self._as_json(content),
                "author": author,
            },
        )
        return self._keep(rows[0]) if rows else None

    def update(
        self, record_id: str, update: RecordUpdate[Content], author: Author
    ) -> Record[Content]:
        """Replace the content of a record, and keep the old version.

        Raises:
            RecordNotFoundError: If there is no such record.
            RecordConflictError: If the update is based on an old version.
        """
        rows = self._database.rows(
            JsonRow,
            CHANGE,
            {
                "id": record_id,
                "kind": self._kind,
                "version": update.version,
                "content": self._as_json(update.content),
                "author": author,
            },
        )
        if not rows:
            self.read(record_id)
            raise RecordConflictError(ServerMessage.CONFLICT)
        return self._keep(rows[0])

    def link_tests(self, tests: Mapping[str, str]) -> None:
        """Record which test automates each case, and clear the link of all others."""
        self._database.execute(LINK_TESTS, {"tests": json.dumps(dict(tests))})

    def _keep(self, row: JsonRow) -> Record[Content]:
        """Add the record's current state to its history."""
        record: Record[Content] = self._record.validate_python(row.data)
        self._database.execute(KEEP_VERSION, [record.id])
        return record

    def _as_json(self, content: Content) -> str:
        return self._content.dump_json(content).decode()
