"""The AI assistant: it explains test results from the data on this site."""

from collections.abc import Callable
from contextlib import AbstractContextManager

from resources.assistant import INSTRUCTIONS, READY_QUESTIONS
from test_runner.server.evidence import EvidenceCollector
from test_runner.server.storage.answers import AnswerStore
from test_runner.server.storage.question_counter import QuestionCounter
from test_runner.server.types.assistant import AssistantAnswer, AssistantQuestion
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.answer_writer import AnswerWriter


class Assistant:
    """Answers one question.

    The database is free while the AI writes, which can take many seconds.
    """

    def __init__(
        self,
        connect: Callable[[], AbstractContextManager[PostgresDatabase]],
        writer: AnswerWriter,
        visitor_key: str,
    ) -> None:
        self._connect = connect
        self._writer = writer
        self._visitor_key = visitor_key

    def answer(self, question: AssistantQuestion, visitor: str) -> AssistantAnswer:
        """Return a saved answer, or have a new one written if the limits allow it."""
        ready_made = READY_QUESTIONS.get(question.topic)
        with self._connect() as database:
            evidence = EvidenceCollector(database)
            data = evidence.collect(question)
            saved = AnswerStore(database).find(question, data) if ready_made else None
            if saved is not None:
                return AssistantAnswer(text=saved, records=evidence.records_in(saved))
            QuestionCounter(database, self._visitor_key).count(visitor)
        # The question is counted now, even if the AI fails.
        written = self._writer.write(INSTRUCTIONS, data, ready_made or question.text)
        with self._connect() as database:
            if ready_made:
                AnswerStore(database).save(question, data, written)
            records = EvidenceCollector(database).records_in(written)
        return AssistantAnswer(text=written, records=records)
