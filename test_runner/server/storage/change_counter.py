"""Counts the changes that visitors make, so that nobody can flood the records."""

from datetime import date
from typing import ClassVar

from resources.messages import ServerMessage
from test_runner.server.storage.question_counter import QuestionCounter
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


class ChangeCounter(QuestionCounter):
    """Counts like the questions to the assistant, in rows of its own.

    The whole site allows five times as many changes as one visitor.
    """

    purpose: ClassVar[str] = "changes "
    refusal: ClassVar[ServerMessage] = ServerMessage.CHANGED_ENOUGH

    def __init__(
        self, database: PostgresDatabase, key: str, most: int, day: date | None = None
    ) -> None:
        super().__init__(database, key, day)
        self.most_per_visitor = most
        self.most_per_day = 5 * most
