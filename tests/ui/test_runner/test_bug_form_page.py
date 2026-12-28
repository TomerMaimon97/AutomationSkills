"""UI tests of the form of a bug."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import PAGE_NAME, BugFactory
from src.backend.types.record import StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.private_only
@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0041")
@pytest.mark.requirement("BUGS-03", "BUGS-04")
@pytest.mark.usefixtures("owner_tab")
def test_a_reported_bug_appears_on_its_case(
    runner_site: TestRunnerPages, stored_case: StoredRecord
) -> None:
    title = BugFactory().title()
    runner_site.bug_form.open()
    runner_site.bug_form.save(title, PAGE_NAME, stored_case.id)
    Verify.element(runner_site.bug.title, Check.TITLE).has_texts([title])

    runner_site.case.open_record(stored_case.id)

    Verify.element(runner_site.case.bugs, Check.LINKED_BUGS).has_texts([title])
