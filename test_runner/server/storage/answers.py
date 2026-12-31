"""Keeps the answers to ready-made questions, so that asking again is free."""

import hashlib
from typing import Final

from resources.assistant import INSTRUCTIONS
from test_runner.server.types.assistant import AssistantQuestion, TextRow
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

FIND: Final = """
SELECT answer AS text FROM test_runner.assistant_answers
WHERE run_id = %s AND topic = %s AND result = %s AND basis = %s"""
SAVE: Final = """
INSERT INTO test_runner.assistant_answers (run_id, topic, result, basis, answer)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (run_id, topic, result)
DO UPDATE SET basis = excluded.basis, answer = excluded.answer, saved_at = now()"""


class AnswerStore:
    """Finds and saves answers by run, topic and test.

    An answer counts only for the data and the instructions it was based on, so a bug that is
    recorded later leads to a new answer.
    """

    def __init__(self, database: PostgresDatabase) -> None:
        self._database = database

    def find(self, question: AssistantQuestion, data: str) -> str | None:
        """Return the saved answer, if there is one for this data."""
        rows = self._database.rows(TextRow, FIND, self._key(question, data))
        return rows[0].text if rows else None

    def save(self, question: AssistantQuestion, data: str, answer: str) -> None:
        """Keep an answer in place of an older one."""
        self._database.execute(SAVE, [*self._key(question, data), answer])

    @staticmethod
    def _key(question: AssistantQuestion, data: str) -> list[object]:
        basis = hashlib.sha256((INSTRUCTIONS + data).encode()).hexdigest()
        return [question.run_id, question.topic, question.result or 0, basis]
