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
from src.backend.types.record import OwnerToken, StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.testcase("TC-0042")
def test_severity_filter_narrows_the_list(
    runner: TestRunnerManager, stored_bug: StoredRecord
) -> None:
    """The severity filter shows a bug only under its own severity.

    Flow: search for the bug, choose another severity, then choose its own.
    """
    runner.ui.bug_list.open()
    runner.ui.bug_list.search(stored_bug.content.title)
    runner.ui.bug_list.choose(SEVERITY_FILTER, OTHER_SEVERITY)
    Verify.element(runner.ui.bug_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner.ui.bug_list.choose(SEVERITY_FILTER, OWN_SEVERITY)

    Verify.element(runner.ui.bug_list.titles, Check.LISTED).has_texts([stored_bug.content.title])


@pytest.mark.testcase("TC-0571")
def test_source_filter_narrows_the_list(
    runner: TestRunnerManager, stored_bug: StoredRecord
) -> None:
    """The source filter shows a bug only under the part of the site that is at fault.

    Flow: search for the bug, choose another source, then choose its own.
    """
    runner.ui.bug_list.open()
    runner.ui.bug_list.search(stored_bug.content.title)
    runner.ui.bug_list.choose(SOURCE_FILTER, OTHER_SOURCE)
    Verify.element(runner.ui.bug_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner.ui.bug_list.choose(SOURCE_FILTER, OWN_SOURCE)

    Verify.element(runner.ui.bug_list.titles, Check.LISTED).has_texts([stored_bug.content.title])
    Verify.element(runner.ui.bug_list.sources, Check.SOURCES).has_texts([OWN_SOURCE])


@pytest.mark.testcase("TC-0043")
def test_an_archived_bug_leaves_the_list(
    runner: TestRunnerManager, owner: OwnerToken, stored_bug: StoredRecord
) -> None:
    """An archived bug leaves the list, and can still be found among the archived ones.

    Flow: archive a bug through the API, search for it in the list, then in the archive.
    """
    archived = NewBug(title=stored_bug.content.title, page=PAGE_NAME, archived=True)
    answer = runner.api.bugs.update(stored_bug.id, stored_bug.version, archived, owner.token)
    Verify.response(answer).has_status(200)

    runner.ui.bug_list.open()
    runner.ui.bug_list.search(stored_bug.content.title)
    Verify.element(runner.ui.bug_list.nothing_matches, Check.NO_RESULTS).is_visible()

    runner.ui.bug_list.archived_only.click()

    Verify.element(runner.ui.bug_list.titles, Check.LISTED).has_texts([stored_bug.content.title])
