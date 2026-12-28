"""axe integration: accessibility checks of the page in the browser."""

from playwright.sync_api import Page
from pydantic import TypeAdapter
from pytest_playwright_axe import Axe

from resources.messages import Attachment, Step
from resources.names import SEVERE_IMPACTS, WCAG_TAGS
from utilities.integrations.allure_utils.allure_report import AllureReport
from utilities.types.accessibility import BrokenRule, Violation


class AxeScanner:
    """Scans one browser tab against WCAG 2.2, levels A and AA."""

    def __init__(self, page: Page) -> None:
        self._page = page
        self._report = AllureReport()

    def severe_violations(self) -> list[Violation]:
        """Return the serious and critical violations. The report shows the milder ones too."""
        with self._report.step(Step.SCAN):
            result = Axe().run(
                self._page,
                options={"runOnly": {"type": "tag", "values": list(WCAG_TAGS)}},
                html_report_generated=False,
                json_report_generated=False,
            )
            self._report.attach_json(Attachment.VIOLATIONS, result["violations"])
        rules = TypeAdapter(list[BrokenRule]).validate_python(result["violations"])
        return sorted(
            Violation(rule=rule.id, element=node.selector)
            for rule in rules
            if rule.impact in SEVERE_IMPACTS
            for node in rule.nodes
        )
