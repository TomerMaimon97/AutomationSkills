"""UI tests of the list of bugs."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import (
    OTHER_SEVERITY,
    OTHER_SOURCE,
    OWN_SEVERITY,
    OWN_SOURCE,
    PAGE_NAME,
    SEVERITY_FILTER,
    SOURCE_FILTER,
)
from resources.types.test_runner.bugs_page import NewBug
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken, StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0042")
def test_severity_filter_narrows_the_list(
    runner_site: TestRunnerPages, stored_bug: StoredRecord
) -> None:
    runner_site.bug_list.open()
    runner_site.bug_list.search(stored_bug.content.title)
    runner_site.bug_list.choose(SEVERITY_FILTER, OTHER_SEVERITY)
    Verify.element(runner_site.bug_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner_site.bug_list.choose(SEVERITY_FILTER, OWN_SEVERITY)

    Verify.element(runner_site.bug_list.titles, Check.LISTED).has_texts([stored_bug.content.title])


@pytest.mark.testcase("TC-0571")
def test_source_filter_narrows_the_list(
    runner_site: TestRunnerPages, stored_bug: StoredRecord
) -> None:
    runner_site.bug_list.open()
    runner_site.bug_list.search(stored_bug.content.title)
    runner_site.bug_list.choose(SOURCE_FILTER, OTHER_SOURCE)
    Verify.element(runner_site.bug_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner_site.bug_list.choose(SOURCE_FILTER, OWN_SOURCE)

    Verify.element(runner_site.bug_list.titles, Check.LISTED).has_texts([stored_bug.content.title])
    Verify.element(runner_site.bug_list.sources, Check.SOURCES).has_texts([OWN_SOURCE])


@pytest.mark.testcase("TC-0043")
def test_an_archived_bug_leaves_the_list(
    runner_site: TestRunnerPages,
    runner_api: TestRunnerApi,
    owner: OwnerToken,
    stored_bug: StoredRecord,
) -> None:
    archived = NewBug(title=stored_bug.content.title, page=PAGE_NAME, archived=True)
    answer = runner_api.bugs.update(stored_bug.id, stored_bug.version, archived, owner.token)
    Verify.response(answer).has_status(200)

    runner_site.bug_list.open()
    runner_site.bug_list.search(stored_bug.content.title)
    Verify.element(runner_site.bug_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner_site.bug_list.archived_only.click()

    Verify.element(runner_site.bug_list.titles, Check.LISTED).has_texts([stored_bug.content.title])
