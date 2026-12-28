"""Counts the questions to the AI assistant, so that its cost has a ceiling."""

import hashlib
import hmac
from datetime import UTC, date, datetime
from typing import ClassVar, Final

from resources.messages import ServerMessage
from test_runner.server.types.record import NumberRow
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

# The row of the whole site.
EVERYONE: Final = ""
# One statement, so two questions at the same time cannot both take the last place.
COUNT: Final = """
INSERT INTO test_runner.assistant_questions AS questions (day, visitor, number)
VALUES (%(day)s, %(visitor)s, 1)
ON CONFLICT (day, visitor) DO UPDATE SET number = questions.number + 1
WHERE questions.number < %(most)s
RETURNING number"""
FORGET: Final = "DELETE FROM test_runner.assistant_questions WHERE day < %s"


class TooManyQuestionsError(Exception):
    """The limit of this visitor, or of the whole site, is reached for today."""


class QuestionCounter:
    """Keeps the counts in the database, because the server runs as several copies.

    A visitor is stored as a keyed hash that differs each day, never as an address.
    """

    # Starts the names of the rows, so another counter can share the table.
    purpose: ClassVar[str] = ""
    refusal: ClassVar[ServerMessage] = ServerMessage.ASKED_ENOUGH
    most_per_visitor = 10
    most_per_day = 50

    def __init__(self, database: PostgresDatabase, key: str, day: date | None = None) -> None:
        self._database = database
        self._key = key.encode()
        self._day = day or datetime.now(UTC).date()

    def count(self, visitor: str) -> None:
        """Count one question.

        Raises:
            TooManyQuestionsError: If a limit is reached. Undo the transaction then.
        """
        text = f"{self._day} {visitor}".encode()
        hashed = hmac.new(self._key, text, hashlib.sha256).hexdigest()
        for name, most in ((hashed, self.most_per_visitor), (EVERYONE, self.most_per_day)):
            parameters = {"day": self._day, "visitor": self.purpose + name, "most": most}
            if not self._database.rows(NumberRow, COUNT, parameters):
                raise TooManyQuestionsError(self.refusal)

    def forget(self) -> None:
        """Remove the counts of earlier days."""
        self._database.execute(FORGET, [self._day])
