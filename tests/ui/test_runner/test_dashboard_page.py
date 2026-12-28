"""UI tests of the dashboard, and of the site and colour switches that every page shares.

Not planned here: how the numbers are counted, which unit tests of the server check, and a
failing server, which uses the same code as the list of test cases.
"""

import pytest

from resources.messages import Check
from resources.names import UrlPattern
from resources.test_data.test_runner.dashboard_page import (
    ALL_SITES,
    FIGURES_OF_ALL,
    FIGURES_OF_ONE,
    ONE_SITE,
    PAGES_OF_ONE,
    SITES,
    SUMMARY,
)
from src.backend.types.record import StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.integrations.playwright_utils.playwright_network import BrowserNetwork
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0566")
def test_dashboard_adds_up_the_chosen_site(
    network: BrowserNetwork, runner_site: TestRunnerPages
) -> None:
    network.mock_json(UrlPattern.DASHBOARD, SUMMARY)
    figures = runner_site.dashboard.figures
    runner_site.dashboard.open()
    for number, figure in enumerate(FIGURES_OF_ALL):
        Verify.element(figures.nth(number), Check.FIGURES).has_texts([figure])
    Verify.element(runner_site.dashboard.names, Check.COVERAGE).has_texts(SITES)

    runner_site.dashboard.choose_site(ONE_SITE)

    for number, figure in enumerate(FIGURES_OF_ONE):
        Verify.element(figures.nth(number), Check.FIGURES).has_texts([figure])
    Verify.element(runner_site.dashboard.names, Check.COVERAGE).has_texts(PAGES_OF_ONE)


@pytest.mark.testcase("TC-0567")
def test_chosen_site_is_kept_between_pages(
    runner_site: TestRunnerPages, stored_case: StoredRecord
) -> None:
    title = stored_case.content.title
    runner_site.dashboard.open()
    runner_site.dashboard.choose_site(ONE_SITE)
    runner_site.dashboard.cases_link.click()
    runner_site.case_list.search(title)
    Verify.element(runner_site.case_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner_site.dashboard.choose_site(ALL_SITES)

    Verify.element(runner_site.case_list.titles, Check.LISTED).has_texts([title])

    runner_site.case.open_record(stored_case.id)
    runner_site.dashboard.choose_site(ONE_SITE)

    runner_site.case_list.search(title)
    Verify.element(runner_site.case_list.nothing_matches, Check.NO_RESULTS).is_visible()
    runner_site.case.open_record(stored_case.id)
    site_switch = Verify.element(runner_site.dashboard.site_switch, Check.CHOSEN_SITE)
    site_switch.contains_text(ONE_SITE)


@pytest.mark.testcase("TC-0568")
def test_chosen_colours_survive_a_reload(runner_site: TestRunnerPages) -> None:
    runner_site.dashboard.open()
    Verify.element(runner_site.dashboard.dark_page, Check.DARK_PAGE).has_count(0)
    runner_site.dashboard.go_dark()
    Verify.element(runner_site.dashboard.dark_page, Check.DARK_PAGE).has_count(1)

    runner_site.page.reload()

    Verify.element(runner_site.dashboard.use_light, Check.DARK_PAGE).is_visible()
    Verify.element(runner_site.dashboard.dark_page, Check.DARK_PAGE).has_count(1)
