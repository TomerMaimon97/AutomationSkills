"""UI tests of the form of a bug."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.bugs_page import PAGE_NAME, BugFactory
from src.backend.types.record import StoredRecord
from src.frontend.pages.test_runner.bug_form_page import BugFormPage
from src.frontend.pages.test_runner.bug_page import BugPage
from src.frontend.pages.test_runner.case_page import CasePage
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.requires_feature("bugs")
@pytest.mark.testcase("TC-0041")
@pytest.mark.requirement("BUGS-03", "BUGS-04")
@pytest.mark.usefixtures("owner_tab")
def test_a_reported_bug_appears_on_its_case(
    bug_form_page: BugFormPage, bug_page: BugPage, case_page: CasePage, stored_case: StoredRecord
) -> None:
    title = BugFactory().title()
    bug_form_page.open()
    bug_form_page.save(title, PAGE_NAME, stored_case.id)
    Verify.element(bug_page.title, Check.TITLE).has_texts([title])

    case_page.open_record(stored_case.id)

    Verify.element(case_page.bugs, Check.LINKED_BUGS).has_texts([title])
