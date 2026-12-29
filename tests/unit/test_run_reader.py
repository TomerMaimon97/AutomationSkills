"""Tests for turning Allure results into a run that may be public."""

import json
from pathlib import Path

import pytest

from resources.names import ENCODING, FileName, SiteName
from resources.test_data.runs import (
    CASE_ID,
    COMMIT,
    ENVIRONMENT_FILE,
    KNOWN_DEFECT_MESSAGE,
    PASSED,
    PLANTED_SECRETS,
    SECRET_MESSAGE,
    START,
    TEST,
)
from src.scripts.run_reader import RunReader
from test_runner.server.types.runs_page import ResultStatus, RunContent, RunResult
from utilities.types.json import Json
from utilities.verifications.verify import Verify


def read(folder: Path, *results: dict[str, Json]) -> RunContent:
    """Write Allure results into a folder, and read them as a run."""
    (folder / FileName.ALLURE_ENVIRONMENT).write_text(ENVIRONMENT_FILE, encoding=ENCODING)
    for number, result in enumerate(results):
        (folder / f"{number}-result.json").write_text(json.dumps(result), encoding=ENCODING)
    return RunReader(folder, {TEST: CASE_ID}).read()


def read_one(folder: Path, **changes: Json) -> RunResult:
    """Read a run with one result."""
    [result] = read(folder, {**PASSED, **changes}).results
    return result


def test_reads_where_when_and_what_ran(tmp_path: Path) -> None:
    """A run holds its site, commit, time, tests and their steps."""
    run = read(tmp_path, PASSED)
    [result] = run.results

    Verify.value((run.site, run.commit)).equals((SiteName.TOOLSHOP, COMMIT))
    Verify.value((run.finished_at - run.started_at).total_seconds()).equals(1.5)
    Verify.value((result.test, result.case_id)).equals((TEST, CASE_ID))
    Verify.value((result.status, result.duration_ms)).equals((ResultStatus.PASSED, 1500))
    Verify.value([step.name for step in result.steps]).equals(["Open the page"])


def test_a_known_defect_is_not_a_plain_skip(tmp_path: Path) -> None:
    """A test that hit a known defect is stored with the ID of the bug, and not as skipped."""
    result = read_one(tmp_path, status="skipped", statusDetails={"message": KNOWN_DEFECT_MESSAGE})

    Verify.value((result.status, result.bug_id)).equals(
        (ResultStatus.KNOWN_DEFECT, "LOGIN-DEFECT-04")
    )
    Verify.value(result.message).equals("expected 200, got 423")


def test_nothing_private_is_kept(tmp_path: Path) -> None:
    """Secrets and local folders are removed from every part of a result."""
    result = read_one(
        tmp_path,
        status="failed",
        statusDetails={"message": SECRET_MESSAGE, "trace": SECRET_MESSAGE},
        steps=[{"name": SECRET_MESSAGE, "status": "failed"}],
        parameters=[{"name": "token", "value": SECRET_MESSAGE}],
    )

    text = str(result)
    for secret in PLANTED_SECRETS:
        Verify.items(text).excludes(secret)
    # What helps to understand the failure stays.
    Verify.items(result.message).includes("expected 200, got 401")
    Verify.items(result.message).includes(str(Path("tests", "api", "test_x.py")))


def test_long_and_coloured_errors_fit(tmp_path: Path) -> None:
    """An error loses its colour codes, and is cut to 4000 characters."""
    message = "\x1b[31mred\x1b[0m \x00" + "x" * 5000
    result = read_one(tmp_path, status="failed", statusDetails={"message": message})

    Verify.value(result.message[:5]).equals("red x")
    Verify.value(len(result.message)).equals(4000)


def test_only_the_last_attempt_and_no_unit_tests_count(tmp_path: Path) -> None:
    """A repeated test counts once, with its last result, and unit tests are left out."""
    retry = {**PASSED, "start": START + 5000, "stop": START + 6000}
    unit = {**PASSED, "fullName": "tests.unit.test_totp#test_code"}
    run = read(tmp_path, {**PASSED, "status": "failed"}, retry, unit)

    Verify.value([result.status for result in run.results]).equals([ResultStatus.PASSED])


def test_an_empty_folder_is_reported(tmp_path: Path) -> None:
    """A folder without results is reported, and not read as an empty run."""
    with pytest.raises(ValueError, match="no test results"):
        RunReader(tmp_path, {}).read()
