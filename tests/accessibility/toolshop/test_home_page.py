"""Accessibility tests of the Toolshop home page."""

import pytest

from resources.messages import Check
from resources.test_data.toolshop.home_page import KNOWN_VIOLATIONS
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications.verify import Verify


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.testcase("TC-0029")
def test_home_page_has_no_new_severe_accessibility_problems(
    toolshop: ToolshopManager, axe_scanner: AxeScanner
) -> None:
    """The home page has no severe accessibility problem that is not already known."""
    toolshop.ui.home.open()
    # The filters load separately, and a scan without them would miss their problems.
    Verify.element(toolshop.ui.home.category_filters.first, Check.CATEGORY_FILTERS).is_visible()

    new = [item for item in axe_scanner.severe_violations() if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
