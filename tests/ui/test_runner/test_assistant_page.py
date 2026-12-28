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
    ATTENTION,
    ATTENTION_ON_SITE,
    FAILED_RESULT,
    LIMIT_REACHED,
    QUESTION_TEXT,
    REAL_CASE,
    SUMMARISE,
    WHY,
    WITHOUT_AI,
)
from resources.test_data.test_runner.dashboard_page import ONE_SITE
from resources.test_data.test_runner.runs_page import FAILED_TITLE, TITLES
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner_pages import TestRunnerPages
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.security
@pytest.mark.testcase("TC-0487")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_answers_about_a_run(
    network: BrowserNetwork, runner_site: TestRunnerPages, stored_run: StoredRun
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner_site.run.open_run(stored_run.id)
    runner_site.assistant.button.click()
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        runner_site.assistant.ask(SUMMARISE)

    Verify.request(request.value).sends({"topic": "run_summary", "run_id": stored_run.id})
    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner_site.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])
    Verify.element(runner_site.assistant.links, Check.LINKED_CASES).has_texts([REAL_CASE])


@pytest.mark.testcase("TC-0488")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_explains_one_failed_test(
    network: BrowserNetwork, runner_site: TestRunnerPages, stored_run: StoredRun
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner_site.run.open_run(stored_run.id)
    runner_site.assistant.open_for(FAILED_TITLE)
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        runner_site.assistant.ask(WHY)

    Verify.request(request.value).sends(
        {"topic": "failure_cause", "run_id": stored_run.id, "result": FAILED_RESULT}
    )
    Verify.element(runner_site.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])


@pytest.mark.testcase("TC-0489")
@pytest.mark.usefixtures("made_up_ai")
def test_a_refused_question_can_be_tried_again(
    network: BrowserNetwork, runner_site: TestRunnerPages, stored_run: StoredRun
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, LIMIT_REACHED, status=429)
    runner_site.run.open_run(stored_run.id)
    runner_site.assistant.button.click()
    runner_site.assistant.type_question(QUESTION_TEXT)
    Verify.element(runner_site.assistant.error, Check.ERROR).contains_text(
        ServerMessage.ASKED_ENOUGH
    )

    network.stop_mocking(UrlPattern.ASSISTANT)
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        runner_site.assistant.try_again.click()

    Verify.request(request.value).sends(
        {"topic": "question", "text": QUESTION_TEXT, "run_id": stored_run.id}
    )
    Verify.element(runner_site.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])


@pytest.mark.testcase("TC-0490")
def test_there_is_no_ai_button_without_a_key(
    network: BrowserNetwork, runner_site: TestRunnerPages, stored_run: StoredRun
) -> None:
    network.mock_json(UrlPattern.SETTINGS, WITHOUT_AI)
    runner_site.run.open_run(stored_run.id)

    Verify.element(runner_site.run.tests, Check.LISTED).has_texts(TITLES)
    Verify.element(runner_site.assistant.any_button, Check.AI_BUTTON).has_count(0)


@pytest.mark.testcase("TC-0570")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_answers_about_the_chosen_site(
    network: BrowserNetwork, runner_site: TestRunnerPages
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner_site.dashboard.open()
    runner_site.dashboard.choose_site(ONE_SITE)
    runner_site.assistant.button.click()
    with network.expect_request(UrlPattern.ASSISTANT) as request:
        runner_site.assistant.ask(ATTENTION)

    Verify.request(request.value).sends({"topic": "question", "text": ATTENTION_ON_SITE})
    Verify.element(runner_site.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])
