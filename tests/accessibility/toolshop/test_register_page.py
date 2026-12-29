"""Accessibility tests of the Toolshop register page."""

import pytest

from resources.messages import Check
from resources.test_data.toolshop.register_page import KNOWN_VIOLATIONS, SCANNED_RULES
from resources.types.toolshop.register_page import RegisterField, ScannedRule
from tests.fixtures.toolshop_manager import ToolshopManager
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.requires_feature("current_frontend")
@pytest.mark.testcase("TC-0161")
@pytest.mark.parametrize("scanned", SCANNED_RULES, ids=[case.name for case in SCANNED_RULES])
def test_register_page_has_no_severe_accessibility_problems(
    toolshop: ToolshopManager, axe_scanner: AxeScanner, scanned: ScannedRule
) -> None:
    """The register page with its errors has no severe accessibility problems, except known bugs.

    Flow: submit the empty form so that every error shows, scan, then check one rule at a time.
    """
    toolshop.ui.register.open()
    toolshop.ui.register.submit()
    Verify.element(toolshop.ui.register.errors, Check.FORM_ERRORS).has_count(len(RegisterField))

    found = [item for item in axe_scanner.severe_violations() if scanned.rule in {None, item.rule}]

    new = [item for item in found if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
    if scanned.defect is not None:
        with KnownDefect(scanned.defect):
            Verify.value(found, Check.VIOLATIONS).equals([])
