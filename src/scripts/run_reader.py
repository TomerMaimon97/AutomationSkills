"""Turns the Allure results of a finished run into a run for Test Runner."""

import re
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Final

from pydantic import TypeAdapter

from resources.messages import ScriptMessage
from resources.names import ENCODING, TESTS_FOLDER, FileName, Folder, ReportField
from src.scripts.text_cleaner import TextCleaner
from src.scripts.types.allure_result import AllureResult
from test_runner.server.types.runs_page import ResultStatus, ResultStep, RunContent, RunResult

RESULT_FILES: Final = "*-result.json"
UNIT_TESTS: Final = f"{TESTS_FOLDER}/{Folder.UNIT_TESTS}/"
# How pytest reports the failure of a check inside KnownDefect.
KNOWN_DEFECT: Final = re.compile(r"XFAIL (?P<bug>[A-Z][A-Z0-9-]*): (?P<message>.*?)(\n\n|\Z)", re.S)
LONGEST_MESSAGE: Final = 4000
LONGEST_NAME: Final = 500
MOST_STEPS: Final = 200


class RunReader:
    """Reads one folder of results. Traces, screenshots and attachments stay out.

    Raises:
        ValueError: If the folder holds no results.
    """

    def __init__(self, folder: Path, cases: Mapping[str, str]) -> None:
        self._folder = folder
        self._cases = cases
        self._cleaner = TextCleaner()

    def read(self) -> RunContent:
        """Return the run, without anything private."""
        results = self._last_attempts()
        if not results:
            raise ValueError(ScriptMessage.NO_RESULTS.format(folder=self._folder))
        target = self._target()
        # The server checks the same, but here a mistake is easier to understand.
        return TypeAdapter(RunContent).validate_python(
            {
                "site": target.get(ReportField.SITE),
                "environment": target.get(ReportField.ENVIRONMENT),
                "commit": target.get(ReportField.COMMIT, ""),
                "started_at": self._moment(min(result.start for result in results)),
                "finished_at": self._moment(max(result.stop for result in results)),
                "results": tuple(self._result(result) for result in results),
            }
        )

    def _last_attempts(self) -> list[AllureResult]:
        """Return the results of the site's tests, and of a repeated test only the last."""
        reader = TypeAdapter(AllureResult)
        files = [reader.validate_json(path.read_bytes()) for path in self._files()]
        oldest_first = sorted((result.start, index) for index, result in enumerate(files))
        last = {
            (files[index].name, files[index].parameters): files[index] for _, index in oldest_first
        }
        return [result for result in last.values() if not self._test(result).startswith(UNIT_TESTS)]

    def _files(self) -> list[Path]:
        return sorted(self._folder.glob(RESULT_FILES))

    def _target(self) -> dict[str, str]:
        text = (self._folder / FileName.ALLURE_ENVIRONMENT).read_text(encoding=ENCODING)
        return dict(line.split("=", maxsplit=1) for line in text.splitlines() if "=" in line)

    def _result(self, result: AllureResult) -> RunResult:
        test, message = self._test(result), result.details.message
        known = KNOWN_DEFECT.match(message)
        parameters = ", ".join(f"{item.name}={item.value}" for item in result.parameters)
        return RunResult(
            test=test,
            case_id=self._cases.get(test),
            bug_id=known["bug"] if known else None,
            status=ResultStatus.KNOWN_DEFECT if known else self._status(result.status),
            duration_ms=max(0, result.stop - result.start),
            parameters=self._cleaner.clean(parameters, LONGEST_NAME),
            message=self._cleaner.clean(known["message"] if known else message, LONGEST_MESSAGE),
            steps=tuple(
                ResultStep(
                    name=self._cleaner.clean(step.name, LONGEST_NAME),
                    status=self._status(step.status),
                )
                for step in result.steps[:MOST_STEPS]
            ),
        )

    @staticmethod
    def _test(result: AllureResult) -> str:
        """Return the test's name as pytest writes it."""
        module, _, test = result.name.partition("#")
        return f"{module.replace('.', '/')}.py::{test}"

    @staticmethod
    def _status(status: str) -> ResultStatus:
        """Return our status. Allure also has "unknown", for a test that did not finish."""
        return ResultStatus(status) if status in set(ResultStatus) else ResultStatus.BROKEN

    @staticmethod
    def _moment(milliseconds: int) -> datetime:
        return datetime.fromtimestamp(milliseconds / 1000, UTC)
