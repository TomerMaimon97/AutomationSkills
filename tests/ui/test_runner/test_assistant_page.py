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
    FLAKY,
    FLAKY_ANSWER,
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
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.security
@pytest.mark.testcase("TC-0487")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_answers_about_a_run(runner: TestRunnerManager, stored_run: StoredRun) -> None:
    """The assistant summarises the open run, shows the answer as text, and links real cases.

    Flow: open a run, ask for a summary, check what the page sends and then how it shows the answer.
    """
    # The answer is made up, because tests never ask a real AI.
    runner.network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner.ui.run.open_run(stored_run.id)
    runner.ui.assistant.open_ai()
    with runner.network.expect_request(UrlPattern.ASSISTANT) as request:
        runner.ui.assistant.ask(SUMMARISE)

    Verify.request(request.value).sends({"topic": "run_summary", "run_id": stored_run.id})
    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner.ui.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])
    Verify.element(runner.ui.assistant.links, Check.LINKED_CASES).has_texts([REAL_CASE])


@pytest.mark.testcase("TC-0488")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_explains_one_failed_test(
    runner: TestRunnerManager, stored_run: StoredRun
) -> None:
    """A question that is asked at a failed test is about that test.

    Flow: open the assistant from the failure, ask why it failed, check that the page sends its ID.
    """
    runner.network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner.ui.run.open_run(stored_run.id)
    runner.ui.assistant.open_for(FAILED_TITLE)
    with runner.network.expect_request(UrlPattern.ASSISTANT) as request:
        runner.ui.assistant.ask(WHY)

    Verify.request(request.value).sends(
        {"topic": "failure_cause", "run_id": stored_run.id, "result": FAILED_RESULT}
    )
    Verify.element(runner.ui.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])


@pytest.mark.testcase("TC-0489")
@pytest.mark.usefixtures("made_up_ai")
def test_a_refused_question_can_be_tried_again(
    runner: TestRunnerManager, stored_run: StoredRun
) -> None:
    """A refused question can be sent again without typing it again.

    Flow: mock a reached limit, ask, read the error, then mock an answer and try again.
    """
    runner.network.mock_json(UrlPattern.ASSISTANT, LIMIT_REACHED, status=429)
    runner.ui.run.open_run(stored_run.id)
    runner.ui.assistant.open_ai()
    runner.ui.assistant.type_question(QUESTION_TEXT)
    Verify.element(runner.ui.assistant.error, Check.ERROR).contains_text(ServerMessage.ASKED_ENOUGH)

    runner.network.stop_mocking(UrlPattern.ASSISTANT)
    runner.network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    with runner.network.expect_request(UrlPattern.ASSISTANT) as request:
        runner.ui.assistant.try_again.click()

    Verify.request(request.value).sends(
        {"topic": "question", "text": QUESTION_TEXT, "run_id": stored_run.id}
    )
    Verify.element(runner.ui.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])


@pytest.mark.testcase("TC-0490")
def test_the_bot_answers_without_an_ai_key(
    runner: TestRunnerManager, stored_run: StoredRun
) -> None:
    """Without a key for the AI, nothing offers the AI, and the bot still answers.

    Flow: open a run, check its failed tests, then ask the bot and look for the AI in the chat.
    """
    runner.network.mock_json(UrlPattern.SETTINGS, WITHOUT_AI)
    runner.ui.run.open_run(stored_run.id)

    # Wait for the results first, or the check below could pass before the page is there.
    Verify.element(runner.ui.run.tests, Check.LISTED).has_texts(TITLES)
    Verify.element(runner.ui.assistant.any_offer, Check.AI_BUTTON).has_count(0)

    runner.ui.assistant.button.click()
    runner.ui.assistant.ask(FLAKY)

    Verify.element(runner.ui.assistant.answer, Check.ANSWER).contains_text(FLAKY_ANSWER)
    Verify.element(runner.ui.assistant.ai, Check.AI_CHOICE).has_count(0)


@pytest.mark.testcase("TC-0570")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_answers_about_the_chosen_site(runner: TestRunnerManager) -> None:
    """On the dashboard, a question is about the site that was chosen.

    Flow: choose a site, ask the AI, check that the question names the site.
    """
    runner.network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner.ui.dashboard.open()
    runner.ui.dashboard.choose_site(ONE_SITE)
    runner.ui.assistant.open_ai()
    with runner.network.expect_request(UrlPattern.ASSISTANT) as request:
        runner.ui.assistant.ask(ATTENTION)

    Verify.request(request.value).sends({"topic": "question", "text": ATTENTION_ON_SITE})
    Verify.element(runner.ui.assistant.answer, Check.ANSWER).has_texts([ANSWER_TEXT])
