"""UI tests of the page of one test case."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import MARKUP, CaseFactory
from src.backend.types.record import OwnerToken, StoredRecord
from tests.fixtures.test_runner_manager import TestRunnerManager
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0038")
def test_markup_in_a_case_is_shown_as_text(runner: TestRunnerManager, owner: OwnerToken) -> None:
    """Markup in a test case is shown as text, and the browser does not run it."""
    new = CaseFactory().with_markup()
    answer = runner.api.cases.create(new, owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRecord)

    runner.ui.case.open_record(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner.ui.case.title, Check.TITLE).has_texts([new.title])
    Verify.element(runner.ui.case.texts, Check.DESCRIPTION).has_texts([MARKUP])
