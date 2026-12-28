"""UI tests of the list of bugs."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import (
    OTHER_SEVERITY,
    OWN_SEVERITY,
    SEVERITY_FILTER,
)
from src.backend.types.record import StoredRecord
from src.pages.test_runner.bug_list_page import BugListPage
from src.pages.test_runner.bug_page import BugPage
from utilities.verifications.verify import Verify


@pytest.mark.private_only
@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0042")
@pytest.mark.requirement("BUGS-01", "BUGS-02")
def test_severity_filter_narrows_the_list(
    bug_list_page: BugListPage, stored_bug: StoredRecord
) -> None:
    bug_list_page.open()
    bug_list_page.search(stored_bug.content.title)
    bug_list_page.choose(SEVERITY_FILTER, OTHER_SEVERITY)
    Verify.element(bug_list_page.nothing_matches, Check.NO_RESULTS).is_visible()

    bug_list_page.choose(SEVERITY_FILTER, OWN_SEVERITY)

    Verify.element(bug_list_page.titles, Check.LISTED).has_texts([stored_bug.content.title])


@pytest.mark.private_only
@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0043")
@pytest.mark.requirement("BUGS-05")
@pytest.mark.usefixtures("owner_tab")
def test_an_archived_bug_leaves_the_list(
    bug_page: BugPage, bug_list_page: BugListPage, stored_bug: StoredRecord
) -> None:
    bug_page.open_record(stored_bug.id)
    bug_page.archive.click()
    bug_page.bring_back.wait_for()

    bug_list_page.open()
    bug_list_page.search(stored_bug.content.title)
    Verify.element(bug_list_page.nothing_matches, Check.NO_RESULTS).is_visible()

    bug_list_page.archived_only.click()

    Verify.element(bug_list_page.titles, Check.LISTED).has_texts([stored_bug.content.title])
