"""Something that answers a question in words, such as an AI model."""

from typing import Protocol


class AnswerError(Exception):
    """There is no answer. The message never holds a key or the question."""


class AnswerWriter(Protocol):
    """Writes an answer that uses only the given data."""

    def write(self, instructions: str, data: str, question: str) -> str:
        """Return the answer as text.

        Raises:
            AnswerError: If there is none.
        """
        ...
