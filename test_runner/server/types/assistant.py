"""Questions to the AI assistant, and its answers."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from pydantic import ConfigDict, Field, StringConstraints, with_config

from resources.messages import ServerMessage
from test_runner.server.types.text import Clean, Identifier

QuestionText = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500), Clean]


class Topic(StrEnum):
    """What a question is about. All but the last are ready-made, and their answers are kept."""

    RUN_SUMMARY = "run_summary"
    RUN_PRIORITIES = "run_priorities"
    RUN_CHANGES = "run_changes"
    FAILURE_CAUSE = "failure_cause"
    FAILURE_KNOWN = "failure_known"
    QUESTION = "question"

    @property
    def needs_result(self) -> bool:
        """Whether it is about one test of a run."""
        return self in {Topic.FAILURE_CAUSE, Topic.FAILURE_KNOWN}


@with_config(ConfigDict(extra="forbid"))
@dataclass(frozen=True, slots=True, kw_only=True)
class AssistantQuestion:
    """A question, and the page it was asked on. The server looks up the data itself."""

    topic: Topic
    run_id: Annotated[int, Field(ge=1, le=2_147_483_647)] | None = None
    # The place of the test in the run, counted from 1.
    result: Annotated[int, Field(ge=1, le=2000)] | None = None
    record_id: Identifier | None = None
    text: QuestionText = ""

    def __post_init__(self) -> None:
        """Refuse a question that lacks what it is about."""
        complete = (
            bool(self.text)
            if self.topic is Topic.QUESTION
            else self.run_id is not None and (self.result is not None) == self.topic.needs_result
        )
        if not complete:
            raise ValueError(ServerMessage.INCOMPLETE_QUESTION)


@dataclass(frozen=True, slots=True, kw_only=True)
class AssistantAnswer:
    """An answer as plain text, and the cases and bugs in it that really exist."""

    text: str
    records: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class TextRow:
    """A row that holds one text."""

    text: str
