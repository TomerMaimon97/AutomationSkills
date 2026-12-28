"""An answer writer that costs nothing, and remembers what it was asked."""

from utilities.types.answer_writer import AnswerError


class FakeAnswerWriter:
    """Gives a fixed answer. Tests change ``answer``, or set it to nothing to make it fail."""

    def __init__(self, answer: str | None) -> None:
        self.answer = answer
        self.asked: list[tuple[str, str, str]] = []

    def write(self, instructions: str, data: str, question: str) -> str:
        """Return the fixed answer."""
        self.asked.append((instructions, data, question))
        if self.answer is None:
            raise AnswerError
        return self.answer
