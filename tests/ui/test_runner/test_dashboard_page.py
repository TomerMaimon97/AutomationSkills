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
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.smoke
@pytest.mark.testcase("TC-0566")
def test_dashboard_adds_up_the_chosen_site(runner: TestRunnerManager) -> None:
    """The dashboard adds up all sites at first, and only the chosen one after that.

    Flow: mock the numbers, check the figures of all sites, choose one site, check its own figures.
    """
    runner.network.mock_json(UrlPattern.DASHBOARD, SUMMARY)
    dashboard = runner.ui.dashboard
    dashboard.open()
    Verify.element(dashboard.cases, Check.FIGURES).has_texts([FIGURES_OF_ALL.cases])
    Verify.element(dashboard.automated, Check.FIGURES).has_texts([FIGURES_OF_ALL.automated])
    Verify.element(dashboard.open_bugs, Check.FIGURES).has_texts([FIGURES_OF_ALL.open_bugs])
    Verify.element(dashboard.names, Check.COVERAGE).has_texts(SITES)

    dashboard.choose_site(ONE_SITE)
    Verify.element(dashboard.cases, Check.FIGURES).has_texts([FIGURES_OF_ONE.cases])
    Verify.element(dashboard.automated, Check.FIGURES).has_texts([FIGURES_OF_ONE.automated])
    Verify.element(dashboard.open_bugs, Check.FIGURES).has_texts([FIGURES_OF_ONE.open_bugs])
    Verify.element(dashboard.names, Check.COVERAGE).has_texts(PAGES_OF_ONE)


@pytest.mark.testcase("TC-0567")
def test_chosen_site_is_kept_between_pages(
    runner: TestRunnerManager, stored_case: StoredRecord
) -> None:
    """The chosen site stays chosen on every page, until the visitor changes it.

    Flow: choose a site on the dashboard, then follow a case of another site through the pages.
    """
    title = stored_case.content.title
    runner.ui.dashboard.open()
    runner.ui.dashboard.choose_site(ONE_SITE)
    runner.ui.dashboard.cases_link.click()

    # The case belongs to another site, so it is only found among all sites.
    runner.ui.case_list.search(title)
    Verify.element(runner.ui.case_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner.ui.dashboard.choose_site(ALL_SITES)
    Verify.element(runner.ui.case_list.titles, Check.LISTED).has_texts([title])

    # On the page of one case, choosing another site opens the list of that site.
    runner.ui.case.open_record(stored_case.id)
    runner.ui.dashboard.choose_site(ONE_SITE)
    runner.ui.case_list.search(title)
    Verify.element(runner.ui.case_list.nothing_matches, Check.NO_RESULTS).is_visible()

    # Opening the case itself does not change the choice.
    runner.ui.case.open_record(stored_case.id)
    site_switch = Verify.element(runner.ui.dashboard.site_switch, Check.CHOSEN_SITE)
    site_switch.contains_text(ONE_SITE)


@pytest.mark.testcase("TC-0568")
def test_chosen_colours_survive_a_reload(runner: TestRunnerManager) -> None:
    """Dark colours stay on after the page is loaded again."""
    runner.ui.dashboard.open()
    Verify.element(runner.ui.dashboard.dark_page, Check.DARK_PAGE).has_count(0)
    runner.ui.dashboard.go_dark()
    Verify.element(runner.ui.dashboard.dark_page, Check.DARK_PAGE).has_count(1)

    runner.ui.page.reload()

    Verify.element(runner.ui.dashboard.use_light, Check.DARK_PAGE).is_visible()
    Verify.element(runner.ui.dashboard.dark_page, Check.DARK_PAGE).has_count(1)
