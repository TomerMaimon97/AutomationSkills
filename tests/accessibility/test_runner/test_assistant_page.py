"""Accessibility tests of the AI assistant."""

import pytest

from resources.messages import Check
from resources.names import Key, UrlPattern
from resources.test_data.test_runner.assistant_page import ANSWER, SUMMARISE
from src.backend.types.test_runner.runs_page import StoredRun
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0491")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_works_for_everyone(
    runner: TestRunnerManager, stored_run: StoredRun, axe_scanner: AxeScanner
) -> None:
    """The AI panel has no severe accessibility problems, and closes with the Escape key.

    Flow: ask the AI about a run, wait for the answer, scan the page, then press Escape.
    """
    # The answer is made up, because tests never ask a real AI.
    runner.network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    runner.ui.run.open_run(stored_run.id)
    runner.ui.assistant.open_ai()
    runner.ui.assistant.ask(SUMMARISE)
    Verify.element(runner.ui.assistant.answer, Check.ANSWER).is_visible()

    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    runner.ui.page.press(Key.ESCAPE)
    Verify.element(runner.ui.assistant.panel, Check.PANEL).has_count(0)
