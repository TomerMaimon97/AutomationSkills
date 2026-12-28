"""Made-up test cases and bugs."""

from typing import Final

from resources.names import EnvironmentName, SiteName
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent, CaseStep, Level, Plan
from test_runner.server.types.starting_records import StartingRecords

FIRST_CASE: Final = "TC-9001"
SECOND_CASE: Final = "TC-9002"
FIRST_BUG: Final = "BASKET-DEFECT-01"
SECOND_BUG: Final = "BASKET-DEFECT-02"
LINKED_TEST: Final = "tests/ui/toolshop/test_basket_page.py::test_basket_keeps_its_products"

CASES: Final = {
    FIRST_CASE: CaseContent(
        title="Basket keeps its products",
        site=SiteName.TOOLSHOP,
        page="basket",
        level=Level.UI,
        environments=tuple(EnvironmentName),
        tags=("happy-path", "smoke"),
        requirements=("BASKET-01", "BASKET-02"),
        steps=(CaseStep(action="Basket keeps its products", expected="The products stay"),),
        automation_plan=Plan.PLANNED,
    ),
    SECOND_CASE: CaseContent(
        title="Basket refuses markup",
        site=SiteName.TOOLSHOP,
        page="basket",
        level=Level.API,
        environments=(EnvironmentName.STAGING, EnvironmentName.PREPROD),
        tags=("security", "edge", "intrusive"),
        requirements=("BASKET-03",),
        steps=(
            CaseStep(
                action="Basket refuses markup",
                expected="422. Expected to fail because of BASKET-DEFECT-01: it gets 200",
            ),
        ),
        automation_plan=Plan.PLANNED,
    ),
}
BUGS: Final = {
    FIRST_BUG: BugContent(
        title="Markup is accepted",
        site=SiteName.TOOLSHOP,
        page="basket",
        description="Markup is accepted. To reproduce it, add <b>.",
        environments=(EnvironmentName.PREPROD,),
        requirements=("BASKET-03",),
        test_cases=(SECOND_CASE,),
    ),
    SECOND_BUG: BugContent(
        title="The total is late",
        site=SiteName.TOOLSHOP,
        page="basket",
        description="The total is late.",
    ),
}
RECORDS: Final = StartingRecords(cases=CASES, bugs=BUGS)
FILE_NAME: Final = "records.yaml"
UNKNOWN_FIELD: Final = """
cases:
  TC-9001: {title: Basket, site: toolshop, page: basket, level: ui, owner: someone}
bugs: {}
"""
