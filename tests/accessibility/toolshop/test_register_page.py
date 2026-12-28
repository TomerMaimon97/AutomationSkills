"""Accessibility tests of the Toolshop register page."""

import pytest

from resources.messages import Check
from resources.names import Defect
from resources.test_data.toolshop.register_page import KNOWN_VIOLATIONS, SCANNED_RULES
from resources.types.toolshop.register_page import RegisterField
from src.pages.toolshop_pages import ToolshopPages
from utilities.integrations.axe_utils.axe_scanner import AxeScanner
from utilities.known_defect import KnownDefect
from utilities.verifications.verify import Verify


@pytest.mark.requires_feature("users", "current_frontend")
@pytest.mark.testcase("TC-0161")
@pytest.mark.requirement("REGISTER-16")
@pytest.mark.parametrize(
    ("rule", "defect"), SCANNED_RULES, ids=[rule or "every rule" for rule, _ in SCANNED_RULES]
)
def test_register_page_has_no_severe_accessibility_problems(
    toolshop: ToolshopPages, axe_scanner: AxeScanner, rule: str | None, defect: Defect | None
) -> None:
    toolshop.register.open()
    toolshop.register.submit()
    Verify.element(toolshop.register.errors, Check.FORM_ERRORS).has_count(len(RegisterField))

    found = [item for item in axe_scanner.severe_violations() if rule in {None, item.rule}]

    new = [item for item in found if item not in KNOWN_VIOLATIONS]
    Verify.value(new, Check.NEW_VIOLATIONS).equals([])
    if defect is not None:
        with KnownDefect(defect):
            Verify.value(found, Check.VIOLATIONS).equals([])
