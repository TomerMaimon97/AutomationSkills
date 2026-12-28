"""Accessibility tests of the Toolshop home page."""

import pytest

from resources.messages import Check
from resources.test_data.toolshop.home_page import KNOWN_VIOLATIONS
from src.frontend.pages.toolshop.home_page import HomePage
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.verifications import ElementVerifier, ValueVerifier


@pytest.mark.smoke
@pytest.mark.prod_safe
@pytest.mark.requires_feature("products", "categories")
@pytest.mark.testcase("TC-0029")
@pytest.mark.requirement("HOME-26")
def test_home_page_has_no_new_severe_accessibility_problems(
    home_page: HomePage, axe_scanner: AxeScanner
) -> None:
    home_page.open()
    # The filters load separately, and a scan without them would miss their problems.
    ElementVerifier(home_page.category_filters.first, Check.CATEGORY_FILTERS).is_visible()

    new = [item for item in axe_scanner.severe_violations() if item not in KNOWN_VIOLATIONS]
    ValueVerifier(new, Check.NEW_VIOLATIONS).equals([])
