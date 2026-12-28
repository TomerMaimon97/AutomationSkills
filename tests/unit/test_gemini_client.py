"""Tests for asking Google's AI, against a stand-in on this computer."""

import pytest

from resources.test_data.assistant import (
    ANSWER,
    FULL_ANSWER,
    NOT_JSON,
    OVERLOADED,
    QUESTION_TEXT,
    UNFINISHED_ANSWER,
)
from tests.fixtures.model_server import ModelServer
from utilities.integrations.gemini_utils.gemini_client import MODELS, GeminiClient
from utilities.types.answer_writer import AnswerError
from utilities.verifications.verify import Verify


def test_a_busy_model_is_replaced_by_the_next(model_server: ModelServer) -> None:
    model_server.answers = {MODELS[0]: (503, OVERLOADED), MODELS[1]: (200, FULL_ANSWER)}

    answer = GeminiClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)

    Verify.value(answer).equals(ANSWER)
    Verify.value(model_server.asked).equals(list(MODELS))


def test_a_model_gets_the_rules_apart_a_limit_and_no_tools(model_server: ModelServer) -> None:
    model_server.answers = {MODELS[0]: (200, FULL_ANSWER)}
    GeminiClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)

    [sent] = model_server.requests
    Verify.items(sent).excludes("tools")
    Verify.items(str(sent["systemInstruction"])).includes("rules").excludes(QUESTION_TEXT)
    Verify.items(str(sent["contents"])).includes(QUESTION_TEXT)
    Verify.items(str(sent["generationConfig"])).includes(
        f"'maxOutputTokens': {GeminiClient.most_tokens}"
    )


def test_a_slow_model_is_not_waited_for(
    model_server: ModelServer, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(GeminiClient, "seconds_per_model", 1)
    model_server.answers = dict.fromkeys(MODELS, (200, FULL_ANSWER))
    model_server.delay = 1.5

    with pytest.raises(AnswerError):
        GeminiClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)


@pytest.mark.parametrize(
    "answer", [(400, OVERLOADED), (429, OVERLOADED), (200, UNFINISHED_ANSWER), (200, NOT_JSON)]
)
def test_a_failure_does_not_repeat_what_was_sent(
    model_server: ModelServer, answer: tuple[int, object]
) -> None:
    model_server.answers = dict.fromkeys(MODELS, answer)

    with pytest.raises(AnswerError) as caught:
        GeminiClient("key", model_server.address).write("rules", "{}", QUESTION_TEXT)

    Verify.items(str(caught.value)).excludes(QUESTION_TEXT)
    Verify.value(caught.value.__context__).equals(None)
