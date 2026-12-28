"""Accessibility tests of the AI assistant."""

import pytest

from resources.messages import Check
from resources.names import Key, UrlPattern
from resources.test_data.test_runner.assistant_page import ANSWER, SUMMARISE
from src.backend.types.test_runner.runs_page import StoredRun
from src.pages.test_runner.assistant_page import AssistantPage
from src.pages.test_runner.run_page import RunPage
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.requires_feature("assistant")
@pytest.mark.testcase("TC-0491")
@pytest.mark.requirement("ASSIST-05")
@pytest.mark.usefixtures("made_up_ai")
def test_assistant_works_for_everyone(
    network: BrowserNetwork,
    run_page: RunPage,
    assistant_page: AssistantPage,
    stored_run: StoredRun,
    axe_scanner: AxeScanner,
) -> None:
    network.mock_json(UrlPattern.ASSISTANT, ANSWER)
    run_page.open_run(stored_run.id)
    assistant_page.button.click()
    assistant_page.ask(SUMMARISE)
    Verify.element(assistant_page.answer, Check.ANSWER).is_visible()

    Verify.value(axe_scanner.severe_violations(), Check.NEW_VIOLATIONS).equals([])

    assistant_page.page.press(Key.ESCAPE)
    Verify.element(assistant_page.panel, Check.PANEL).has_count(0)
