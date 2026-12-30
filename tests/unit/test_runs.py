"""Tests for storing and reading runs on the Test Runner server. They need a database."""

from dataclasses import replace

import pytest
from pydantic import TypeAdapter

from resources.messages import Check, ServerMessage
from resources.names import EnvironmentVariable, ServerPath
from resources.test_data.server import (
    INVALID_RUN_FIELDS,
    INVALID_RUN_SEARCHES,
    MARKUP_ERROR,
    OWNER_TOKEN,
    RUN,
    SETTINGS,
    UPLOAD_TOKEN,
)
from test_runner.server.app import create_app
from test_runner.server.online import OnlineServer
from test_runner.server.request_guard import RequestGuard
from test_runner.server.types.runs_page import CaseResult, ResultStatus, Run, RunList
from test_runner.server.types.services import Services
from tests.fixtures.closed_database import ClosedDatabase
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.types.server import ServerRequest
from utilities.verifications.verify import Verify

ADD = ServerRequest(method="POST", path=ServerPath.RUNS, data=RUN, token=UPLOAD_TOKEN)
FIND = ServerRequest(method="GET", path=ServerPath.RUNS, params={"site": "saucedemo"})


def add(server: ServerClient) -> Run:
    """Store the made-up run, and return it as visitors see it."""
    run_id = Verify.response(server.send(ADD)).has_status(201).fits(Run).id
    path = ServerPath.RUN.format(run_id=run_id)
    answer = server.send(ServerRequest(method="GET", path=path))
    return Verify.response(answer).has_status(200).fits(Run)


def test_a_run_is_stored_with_its_failures_first(server: ServerClient) -> None:
    """A stored run lists failures first, then known defects, and counts each result."""
    run = add(server)

    Verify.value([result.status for result in run.results]).equals(
        [ResultStatus.FAILED, ResultStatus.KNOWN_DEFECT, ResultStatus.PASSED]
    )
    Verify.value(run.results[0].message).equals(MARKUP_ERROR)
    Verify.value(run.counts).equals(
        {ResultStatus.FAILED: 1, ResultStatus.KNOWN_DEFECT: 1, ResultStatus.PASSED: 1}
    )


def test_runs_are_listed_and_filtered(server: ServerClient) -> None:
    """A run is listed only under its own environment."""
    run = add(server)
    expected = {"prod": [run.id], "staging": []}

    for environment, ids in expected.items():
        params = {**FIND.params, "environment": environment}
        found = Verify.response(server.send(replace(FIND, params=params))).has_status(200)
        Verify.value([item.id for item in found.fits(RunList).items], environment).equals(ids)


def test_a_case_shows_its_latest_results(server: ServerClient) -> None:
    """A test case shows the run and the result of its test."""
    run = add(server)
    results = ServerPath.CASE_RESULTS.format(record_id="TC-9999")

    answer = server.send(ServerRequest(method="GET", path=results))

    Verify.response(answer).has_status(200)
    found = TypeAdapter(list[CaseResult]).validate_python(answer.json())
    Verify.value([(item.run.id, item.status) for item in found]).equals(
        [(run.id, ResultStatus.FAILED)]
    )


def test_the_same_run_is_refused_the_second_time(server: ServerClient) -> None:
    """The same run can be added only once."""
    add(server)

    answer = server.send(ADD)

    Verify.response(answer).has_status(409)
    Verify.value(answer.json(), Check.ANSWER).equals({"detail": ServerMessage.RUN_EXISTS})


def test_an_unknown_run_is_not_found(server: ServerClient) -> None:
    """A run that does not exist is reported as not found."""
    path = ServerPath.RUN.format(run_id=2_000_000_000)

    Verify.response(server.send(ServerRequest(method="GET", path=path))).has_status(404)


def test_adding_a_run_needs_the_upload_token_or_the_owner(server: ServerClient) -> None:
    """Only the upload token and the owner can add a run, and a similar token cannot."""
    for wrong in (None, UPLOAD_TOKEN[:-1], UPLOAD_TOKEN + "x"):
        Verify.response(server.send(replace(ADD, token=wrong))).has_status(401)
    Verify.response(server.send(replace(ADD, token=OWNER_TOKEN))).has_status(201)


def test_the_upload_token_can_only_add_runs(server: ServerClient) -> None:
    """The upload token cannot create a test case."""
    case = ServerRequest(method="POST", path=ServerPath.CASES, data={}, token=UPLOAD_TOKEN)

    Verify.response(server.send(case)).has_status(401)


def test_an_empty_token_never_matches_a_missing_setting() -> None:
    """A server without tokens refuses an empty token, and does not take it for a match."""
    server = ServerClient(create_app(Services(database=ClosedDatabase())))

    for headers in ({"Authorization": "Bearer "}, {"Authorization": "Bearer"}, {}):
        answer = server.send(replace(ADD, token=None, headers=headers))
        Verify.response(answer).has_status(401)


@pytest.mark.parametrize(
    "fields", INVALID_RUN_FIELDS, ids=[str(fields)[:40] for fields in INVALID_RUN_FIELDS]
)
def test_invalid_runs_are_refused(server: ServerClient, fields: dict[str, object]) -> None:
    """A run with an invalid field is refused."""
    data = {**RUN, **fields}
    answer = server.send(replace(ADD, data=data))  # type: ignore[arg-type]

    Verify.response(answer).has_status(422)


@pytest.mark.parametrize("params", INVALID_RUN_SEARCHES, ids=str)
def test_invalid_run_searches_are_refused(
    server: ServerClient, params: dict[str, str | int]
) -> None:
    """A search with an invalid filter is refused."""
    Verify.response(server.send(replace(FIND, params=params))).has_status(422)


def test_only_adding_a_run_may_send_more_data(server: ServerClient) -> None:
    """Adding a run may send more data than other requests, up to a limit of its own."""
    more = b"x" * (RequestGuard.most_bytes + 1)
    too_much = b"x" * (RequestGuard.most_run_bytes + 1)

    # Refused for its content here, and not for its size.
    Verify.response(server.send(replace(ADD, content=more))).has_status(422)
    Verify.response(server.send(replace(ADD, content=too_much))).has_status(413)
    for other in (replace(ADD, path=ServerPath.CASES), replace(ADD, method="GET")):
        Verify.response(server.send(replace(other, content=more))).has_status(413)


def test_the_upload_token_is_optional_but_never_short() -> None:
    """The server starts without an upload token, but not with one that is easy to guess."""
    name = EnvironmentVariable.UPLOAD_TOKEN
    without = {key: value for key, value in SETTINGS.items() if key != name}

    Verify.value(OnlineServer(without).services.upload_token).equals("")
    with pytest.raises(ValueError, match=name):
        OnlineServer({**SETTINGS, name: "short"})
