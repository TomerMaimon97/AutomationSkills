"""UI tests of the AI assistant.

Not planned here: limits, hostile questions and what is sent to the AI, which unit tests of
the server check, and the quality of real answers, which nobody can check automatically.
"""

import pytest

from resources.messages import Check, ServerMessage
from resources.names import UrlPattern
from resources.test_data.test_runner.assistant_page import (
    ANSWER,
    ANSWER_TEXT,
    FAILED_RESULT,
    LIMIT_REACHED,
    QUESTION_TEXT,
    REAL_CASE,
    SUMMARISE,
    WHY,
    WITHOUT_AI,
)
from resources.test_data.test_runner.runs_page import FAILED_TITLE, TITLES
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner.assistant_page import AssistantPage
from src.pages.test_runner.run_page import RunPage
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.security
@pytest.mark.private_only
@pytest.mark.requires_feature("assistant")
@pytest.mark.testcase("TC-0487")
@pytest.mark.requirement("ASSIST-01", "ASSIST-02")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_answers_about_a_run(
    network: BrowserNetwork,
    run_page: RunPage,
    assistant_page: AssistantPage,
    stored_run: StoredRun,
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    run_page.open_run(stored_run.id)
    assistant_page.button.click()
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        assistant_page.ask(SUMMARISE)

    Verify.request(request.value).sends({"topic": "run_summary", "run_id": stored_run.id})
    # Markup that the browser had run would no longer be part of the text.
    Verify.element(assistant_page.answer, Check.ANSWER).has_texts([ANSWER_TEXT])
    Verify.element(assistant_page.links, Check.LINKED_CASES).has_texts([REAL_CASE])


@pytest.mark.private_only
@pytest.mark.requires_feature("assistant")
@pytest.mark.testcase("TC-0488")
@pytest.mark.requirement("ASSIST-01")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_explains_one_failed_test(
    network: BrowserNetwork,
    run_page: RunPage,
    assistant_page: AssistantPage,
    stored_run: StoredRun,
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    run_page.open_run(stored_run.id)
    assistant_page.open_for(FAILED_TITLE)
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        assistant_page.ask(WHY)

    Verify.request(request.value).sends(
        {"topic": "failure_cause", "run_id": stored_run.id, "result": FAILED_RESULT}
    )
    Verify.element(assistant_page.answer, Check.ANSWER).has_texts([ANSWER_TEXT])


@pytest.mark.private_only
@pytest.mark.requires_feature("assistant")
@pytest.mark.testcase("TC-0489")
@pytest.mark.requirement("ASSIST-03")
@pytest.mark.usefixtures("made_up_ai")
def test_a_refused_question_can_be_tried_again(
    network: BrowserNetwork,
    run_page: RunPage,
    assistant_page: AssistantPage,
    stored_run: StoredRun,
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, LIMIT_REACHED, status=429)
    run_page.open_run(stored_run.id)
    assistant_page.button.click()
    assistant_page.type_question(QUESTION_TEXT)
    Verify.element(assistant_page.error, Check.ERROR).contains_text(ServerMessage.ASKED_ENOUGH)

    network.stop_mocking(UrlPattern.ASSISTANT)
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        assistant_page.try_again.click()

    Verify.request(request.value).sends(
        {"topic": "question", "text": QUESTION_TEXT, "run_id": stored_run.id}
    )
    Verify.element(assistant_page.answer, Check.ANSWER).has_texts([ANSWER_TEXT])


@pytest.mark.private_only
@pytest.mark.requires_feature("assistant")
@pytest.mark.testcase("TC-0490")
@pytest.mark.requirement("ASSIST-04")
def test_there_is_no_ai_button_without_a_key(
    network: BrowserNetwork,
    run_page: RunPage,
    assistant_page: AssistantPage,
    stored_run: StoredRun,
) -> None:
    network.mock_json(UrlPattern.SIGN_IN, WITHOUT_AI)
    run_page.open_run(stored_run.id)

    Verify.element(run_page.tests, Check.LISTED).has_texts(TITLES)
    Verify.element(assistant_page.any_button, Check.AI_BUTTON).has_count(0)
