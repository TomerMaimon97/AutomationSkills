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
from src.pages.test_runner.case_list_page import CaseListPage
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0031")
@pytest.mark.requirement("CASES-01", "CASES-02")
def test_search_and_filters_narrow_the_list(
    case_list_page: CaseListPage, stored_case: StoredRecord
) -> None:
    case_list_page.open()
    case_list_page.search(stored_case.content.title)
    Verify.element(case_list_page.titles, Check.LISTED).has_texts([stored_case.content.title])

    case_list_page.choose(LEVEL_FILTER, OTHER_LEVEL)

    Verify.element(case_list_page.nothing_matches, Check.NO_RESULTS).is_visible()
    Verify.element(case_list_page.titles, Check.LISTED).has_count(0)

    case_list_page.choose(LEVEL_FILTER, OWN_LEVEL)

    Verify.element(case_list_page.titles, Check.LISTED).has_texts([stored_case.content.title])


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0333")
@pytest.mark.requirement("CASES-02")
def test_search_keeps_every_typed_letter(
    case_list_page: CaseListPage, stored_case: StoredRecord
) -> None:
    title = stored_case.content.title
    case_list_page.open()
    case_list_page.search_box.type(title, TYPING_PAUSE)

    Verify.element(case_list_page.search_box, Check.SEARCH_BOX).has_value(title)
    Verify.element(case_list_page.titles, Check.LISTED).has_texts([title])


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0032")
@pytest.mark.requirement("CASES-03")
def test_filters_survive_a_reload(case_list_page: CaseListPage, stored_case: StoredRecord) -> None:
    title = stored_case.content.title
    case_list_page.open()
    case_list_page.search(title)
    Verify.element(case_list_page.titles, Check.LISTED).has_texts([title])

    case_list_page.page.reload()

    Verify.element(case_list_page.search_box, Check.SEARCH_BOX).has_value(title)
    Verify.element(case_list_page.titles, Check.LISTED).has_texts([title])


@pytest.mark.private_only
@pytest.mark.requires_feature("cases")
@pytest.mark.testcase("TC-0039")
@pytest.mark.requirement("CASES-11")
def test_list_recovers_from_a_server_error(
    network: BrowserNetwork, case_list_page: CaseListPage, stored_case: StoredRecord
) -> None:
    network.mock_json(UrlPattern.CASES, UNAVAILABLE, status=503)
    case_list_page.open()
    Verify.element(case_list_page.error, Check.ERROR).contains_text(UNAVAILABLE_TEXT)

    network.stop_mocking(UrlPattern.CASES)
    case_list_page.try_again.click()

    Verify.element(case_list_page.titles.first, Check.LISTED).is_visible()
    Verify.element(case_list_page.error, Check.ERROR).has_count(0)
    case_list_page.search(stored_case.content.title)
    Verify.element(case_list_page.titles, Check.LISTED).has_texts([stored_case.content.title])
