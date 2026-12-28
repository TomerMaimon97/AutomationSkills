"""Reads test cases and bugs from the project's documents."""

import re
from collections.abc import Iterator
from pathlib import Path
from typing import Final

from resources.names import ENCODING, EnvironmentName, SiteName
from scripts.case_scanner import ROOT
from test_runner.server.types.bugs_page import BugContent
from test_runner.server.types.cases_page import CaseContent, CaseStep, Level, Plan

PLANS: Final = ROOT / "documents" / "test_plans"
REQUIREMENTS: Final = ROOT / "documents" / "srs"
DOCUMENTS: Final = "*/*.md"
_CASE_ROW: Final = re.compile(r"^\| TC-\d+ \|.*\|$", re.MULTILINE)
_DEFECT: Final = re.compile(
    r"^- \*\*(?P<id>[A-Z]+-DEFECT-\d+)\*\*(?: \((?P<notes>[^)]*)\))?: (?P<text>.+)$", re.MULTILINE
)
_DEFECT_START: Final = re.compile(r"^- \*\*[A-Z]+-DEFECT-\d+\*\*", re.MULTILINE)
_DEFECT_ID: Final = re.compile(r"[A-Z]+-DEFECT-\d+")
_REQUIREMENT: Final = re.compile(r"[A-Z]+-\d+")
_SENTENCE_END: Final = re.compile(r"[.:](?:\s|$)")
_ALL: Final = "all"
_YES: Final = "yes"
_SMOKE: Final = "smoke"
_INTRUSIVE: Final = "intrusive"
_TITLE_LENGTH: Final = 200


class DocumentReader:
    """Reads test cases from the test plans, and bugs from the requirements."""

    def __init__(self, plans: Path = PLANS, requirements: Path = REQUIREMENTS) -> None:
        self._plans = plans
        self._requirements = requirements

    def cases(self) -> dict[str, CaseContent]:
        """Return every planned test case, by ID."""
        return {cells[0]: self._case(path, cells) for path, cells in self._rows()}

    def bugs(self) -> dict[str, BugContent]:
        """Return every known defect, by ID."""
        cases = self._cases_by_defect()
        return {
            match["id"]: self._bug(path, match, tuple(cases.get(match["id"], ())))
            for path in sorted(self._requirements.glob(DOCUMENTS))
            for match in _DEFECT.finditer(path.read_text(encoding=ENCODING))
        }

    def count_defects(self) -> int:
        """Return how many lines describe a defect, whether or not they can be read."""
        return sum(
            len(_DEFECT_START.findall(path.read_text(encoding=ENCODING)))
            for path in self._requirements.glob(DOCUMENTS)
        )

    def _rows(self) -> Iterator[tuple[Path, list[str]]]:
        """Return the cells of every test case in the plans."""
        for path in sorted(self._plans.glob(DOCUMENTS)):
            for row in _CASE_ROW.findall(path.read_text(encoding=ENCODING)):
                yield path, [cell.strip() for cell in row.strip("|").split("|")]

    def _cases_by_defect(self) -> dict[str, list[str]]:
        cases: dict[str, list[str]] = {}
        for _, cells in self._rows():
            for defect in dict.fromkeys(_DEFECT_ID.findall(cells[-1])):
                cases.setdefault(defect, []).append(cells[0])
        return cases

    @staticmethod
    def _case(path: Path, cells: list[str]) -> CaseContent:
        _, test, requirements, kinds, level, environments, prod_safe, smoke, expected = cells
        title = test.strip("`").removeprefix("test_").replace("_", " ").capitalize()
        tags = [kind.strip().lower().replace(" ", "-") for kind in kinds.split(",")]
        tags += [_SMOKE] * (smoke == _YES) + [_INTRUSIVE] * (_INTRUSIVE in prod_safe)
        return CaseContent(
            title=title,
            site=SiteName(path.parent.name),
            page=path.stem,
            level=Level(level.lower()),
            environments=tuple(EnvironmentName)
            if environments == _ALL
            else DocumentReader._environments(environments),
            tags=tuple(tags),
            requirements=tuple(_REQUIREMENT.findall(requirements)),
            steps=(CaseStep(action=title, expected=expected.replace("**", "")),),
            automation_plan=Plan.PLANNED,
        )

    @staticmethod
    def _bug(path: Path, match: re.Match[str], cases: tuple[str, ...]) -> BugContent:
        text, notes = match["text"], match["notes"] or ""
        title = _SENTENCE_END.split(text, maxsplit=1)[0][:_TITLE_LENGTH]
        return BugContent(
            title=title[0].upper() + title[1:],
            site=SiteName(path.parent.name),
            page=path.stem,
            description=text,
            environments=DocumentReader._environments(notes),
            requirements=tuple(_REQUIREMENT.findall(notes)),
            test_cases=cases,
        )

    @staticmethod
    def _environments(text: str) -> tuple[EnvironmentName, ...]:
        """Return the environments that a text names. Whole words only: "preprod" is not "prod"."""
        words = set(re.findall(r"\w+", text))
        return tuple(name for name in EnvironmentName if name in words)
