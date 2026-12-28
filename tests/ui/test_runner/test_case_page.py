"""UI tests of the page of one test case."""

import pytest

from resources.messages import Check
from resources.test_data.test_runner.cases_page import MARKUP, CaseFactory
from src.backend.pages.test_runner_api import TestRunnerApi
from src.backend.types.record import OwnerToken, StoredRecord
from src.pages.test_runner_pages import TestRunnerPages
from utilities.verifications.verify import Verify

pytestmark = pytest.mark.private_only


@pytest.mark.security
@pytest.mark.intrusive
@pytest.mark.testcase("TC-0038")
def test_markup_in_a_case_is_shown_as_text(
    runner_api: TestRunnerApi, owner: OwnerToken, runner_site: TestRunnerPages
) -> None:
    new = CaseFactory().with_markup()
    answer = runner_api.cases.create(new, owner.token)
    stored = Verify.response(answer).has_status(201).fits(StoredRecord)

    runner_site.case.open_record(stored.id)

    # Markup that the browser had run would no longer be part of the text.
    Verify.element(runner_site.case.title, Check.TITLE).has_texts([new.title])
    Verify.element(runner_site.case.texts, Check.DESCRIPTION).has_texts([MARKUP])
