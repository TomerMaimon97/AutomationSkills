"""Tests for asking an AI model, against a stand-in on this computer."""

import pytest
from pydantic import TypeAdapter

from resources.test_data.assistant import (
    ANSWER,
    FULL_ANSWER,
    NOT_JSON,
    OVERLOADED,
    QUESTION_TEXT,
    UNFINISHED_ANSWER,
)
from tests.fixtures.model_server import ModelServer
from utilities.integrations.openrouter_utils.openrouter_client import MODELS, OpenRouterClient
from utilities.types.answer_writer import AnswerError
from utilities.verifications.verify import Verify


def test_a_busy_model_is_replaced_by_the_next(model_server: ModelServer) -> None:
    """When the first AI model is busy, the next one is asked."""
    model_server.answers = {MODELS[0]: (503, OVERLOADED), MODELS[1]: (200, FULL_ANSWER)}

    answer = OpenRouterClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)

    Verify.value(answer).equals(ANSWER)
    Verify.value(model_server.asked).equals(list(MODELS))


def test_a_model_gets_the_rules_apart_a_limit_and_no_tools(model_server: ModelServer) -> None:
    """The AI gets its rules apart from the data, a limit on its answer, and no tools."""
    model_server.answers = {MODELS[0]: (200, FULL_ANSWER)}
    OpenRouterClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)

    [sent] = model_server.requests
    Verify.items(sent).excludes("tools")
    rules, data = TypeAdapter(list[dict[str, str]]).validate_python(sent["messages"])
    Verify.value(rules).equals({"role": "system", "content": "rules"})
    Verify.items(data["content"]).includes(QUESTION_TEXT)
    Verify.value(sent["max_tokens"]).equals(OpenRouterClient.most_tokens)


def test_only_free_models_are_asked() -> None:
    """Every model that we use is free."""
    for model in MODELS:
        Verify.value(model.endswith(":free"), model).equals(expected=True)


def test_a_slow_model_is_not_waited_for(
    model_server: ModelServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A model that takes too long is given up."""
    monkeypatch.setattr(OpenRouterClient, "seconds_per_model", 1)
    model_server.answers = dict.fromkeys(MODELS, (200, FULL_ANSWER))
    model_server.delay = 1.5

    with pytest.raises(AnswerError):
        OpenRouterClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)


@pytest.mark.parametrize(
    "answer",
    [
        (400, OVERLOADED),
        (429, OVERLOADED),
        (200, UNFINISHED_ANSWER),
        (200, NOT_JSON),
        (200, OVERLOADED),
    ],
)
def test_a_failure_does_not_repeat_what_was_sent(
    model_server: ModelServer, answer: tuple[int, object]
) -> None:
    """An error of the AI does not show the question that was sent."""
    model_server.answers = dict.fromkeys(MODELS, answer)

    with pytest.raises(AnswerError) as caught:
        OpenRouterClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)

    Verify.items(str(caught.value)).excludes(QUESTION_TEXT)
    Verify.value(caught.value.__context__).equals(None)
