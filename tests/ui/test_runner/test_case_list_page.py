"""UI tests of the list of test cases.

Not planned here: the number of pages and every filter, which unit tests of the server
check, and other browsers and phones, which have their own step in the status.
"""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.test_runner.cases_page import (
    LEVEL_FILTER,
    OTHER_LEVEL,
    OWN_LEVEL,
    TYPING_PAUSE,
    UNAVAILABLE,
    UNAVAILABLE_TEXT,
)
from src.backend.types.record import StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0031")
def test_search_and_filters_narrow_the_list(
    runner: TestRunnerManager, stored_case: StoredRecord
) -> None:
    """A search finds a test case, and a filter shows it only under its own level.

    Flow: search for the case, choose another level, then choose its own.
    """
    runner.ui.case_list.open()
    runner.ui.case_list.search(stored_case.content.title)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([stored_case.content.title])

    runner.ui.case_list.choose(LEVEL_FILTER, OTHER_LEVEL)

    Verify.element(runner.ui.case_list.nothing_matches, Check.NO_RESULTS).is_visible()
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_count(0)

    runner.ui.case_list.choose(LEVEL_FILTER, OWN_LEVEL)

    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([stored_case.content.title])


@pytest.mark.testcase("TC-0333")
def test_search_keeps_every_typed_letter(
    runner: TestRunnerManager, stored_case: StoredRecord
) -> None:
    """No letter is lost while someone types in the search box and the list loads."""
    title = stored_case.content.title
    runner.ui.case_list.open()
    runner.ui.case_list.search_box.type(title, TYPING_PAUSE)

    Verify.element(runner.ui.case_list.search_box, Check.SEARCH_BOX).has_value(title)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([title])


@pytest.mark.testcase("TC-0032")
def test_filters_survive_a_reload(runner: TestRunnerManager, stored_case: StoredRecord) -> None:
    """A search is still there after the page is loaded again."""
    title = stored_case.content.title
    runner.ui.case_list.open()
    runner.ui.case_list.search(title)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([title])

    runner.ui.page.reload()

    Verify.element(runner.ui.case_list.search_box, Check.SEARCH_BOX).has_value(title)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([title])


@pytest.mark.testcase("TC-0039")
def test_list_recovers_from_a_server_error(
    runner: TestRunnerManager, stored_case: StoredRecord
) -> None:
    """When the server fails, the list says so and can be loaded again.

    Flow: mock an error, open the list, remove the mock, try again, then search.
    """
    runner.network.mock_json(UrlPattern.CASES, UNAVAILABLE, status=503)
    runner.ui.case_list.open()
    Verify.element(runner.ui.case_list.error, Check.ERROR).contains_text(UNAVAILABLE_TEXT)

    runner.network.stop_mocking(UrlPattern.CASES)
    runner.ui.case_list.try_again.click()

    Verify.element(runner.ui.case_list.titles.first, Check.LISTED).is_visible()
    Verify.element(runner.ui.case_list.error, Check.ERROR).has_count(0)
    runner.ui.case_list.search(stored_case.content.title)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([stored_case.content.title])
