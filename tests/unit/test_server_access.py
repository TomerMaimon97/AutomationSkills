"""Tests that Test Runner refuses the wrong people and hostile requests."""

from contextlib import AbstractContextManager, nullcontext
from dataclasses import replace

import pytest

from resources.messages import Check, Failure, ServerMessage
from resources.names import ServerPath
from resources.test_data.server import (
    ADDRESS_HEADER,
    CASE,
    CLOSED_DATABASE,
    HOSTILE_TEXTS,
    INVALID_FIELDS,
    INVALID_SEARCHES,
    LOCAL_DATABASES,
    OTHER_DATABASES,
    OTHER_VISITOR,
    OWNER_TOKEN,
    UPLOAD_TOKEN,
    VISITOR,
    WRITES,
    unsigned_token,
)
from test_runner.server.app import create_app
from test_runner.server.request_guard import RequestGuard
from test_runner.server.request_limiter import RequestLimiter
from test_runner.server.types.services import Services
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.server import ServerRequest
from utilities.verifications.verify import Verify

ADD_RUN = WRITES[-1]
READ_CASES = ServerRequest(method="GET", path=ServerPath.CASES)


def no_database() -> AbstractContextManager[PostgresDatabase]:
    """Fail as a database that does not answer."""
    raise ConnectionError(Failure.NO_DATABASE.format(problem=CLOSED_DATABASE))


@pytest.fixture
def closed_server() -> ServerClient:
    """Start a server whose database never answers, so refusals must come first."""
    return ServerClient(
        create_app(
            Services(connect=no_database, owner_token=OWNER_TOKEN, upload_token=UPLOAD_TOKEN)
        )
    )


@pytest.mark.parametrize("request_", WRITES, ids=lambda item: f"{item.method} {item.path}")
def test_a_wrong_token_is_refused(closed_server: ServerClient, request_: ServerRequest) -> None:
    wrong_tokens = (
        "abc",
        OWNER_TOKEN[:-1],
        OWNER_TOKEN + "x",
        OWNER_TOKEN.upper(),
        unsigned_token("owner"),
    )
    for token in wrong_tokens:
        Verify.response(closed_server.send(replace(request_, token=token))).has_status(401)
    # The database is only asked, and does not answer, once the owner is recognised.
    owner = closed_server.send(replace(request_, token=OWNER_TOKEN))
    Verify.response(owner).has_status(503)


@pytest.mark.parametrize("request_", WRITES, ids=lambda item: f"{item.method} {item.path}")
def test_no_token_works_when_none_is_set(request_: ServerRequest) -> None:
    server = ServerClient(create_app(Services(connect=no_database)))

    Verify.response(server.send(replace(request_, token=OWNER_TOKEN))).has_status(401)


def test_nobody_adds_runs_without_a_token(closed_server: ServerClient) -> None:
    for headers in ({"Authorization": "Bearer "}, {"Authorization": "Bearer"}, {}):
        Verify.response(closed_server.send(replace(ADD_RUN, headers=headers))).has_status(401)


def test_visitors_change_records_up_to_a_daily_limit(tables: PostgresDatabase) -> None:
    services = Services(
        connect=lambda: nullcontext(tables),
        owner_token=OWNER_TOKEN,
        address_header=ADDRESS_HEADER,
        most_changes=2,
    )
    server = ServerClient(create_app(services))
    visitor = replace(WRITES[0], headers={ADDRESS_HEADER: VISITOR})

    created = server.send(visitor)
    Verify.response(created).has_status(201)
    Verify.value(created.json()["created_by"], Check.ANSWER).equals("visitor")  # type: ignore[index]
    Verify.response(server.send(visitor)).has_status(201)

    refused = server.send(visitor)
    Verify.response(refused).has_status(429)
    Verify.value(refused.json(), Check.ANSWER).equals({"detail": ServerMessage.CHANGED_ENOUGH})
    # The limit is for one visitor, and not for the owner.
    other = replace(visitor, headers={ADDRESS_HEADER: OTHER_VISITOR})
    for allowed in (other, replace(visitor, token=OWNER_TOKEN)):
        Verify.response(server.send(allowed)).has_status(201)


def test_a_failing_database_reveals_nothing(closed_server: ServerClient) -> None:
    answer = closed_server.send(READ_CASES)

    Verify.response(answer).has_status(503)
    Verify.value(answer.json(), Check.ANSWER).equals({"detail": ServerMessage.UNAVAILABLE})


def test_too_many_requests_from_one_address_are_refused() -> None:
    services = Services(connect=no_database, address_header=ADDRESS_HEADER)
    server = ServerClient(create_app(services, RequestLimiter(most=2)))
    settings = ServerRequest(method="GET", path=ServerPath.SETTINGS)

    # The last part of an IPv6 address is free to choose, so it must not help.
    statuses = [
        server.send(replace(settings, headers={ADDRESS_HEADER: f"2001:db8::{part}"})).status
        for part in (1, 2, 3)
    ]
    Verify.value(statuses, Check.ANSWER).equals([200, 200, 429])
    other = server.send(replace(settings, headers={ADDRESS_HEADER: "203.0.113.5"}))
    Verify.response(other).has_status(200)


def test_the_request_count_starts_again_and_stays_small() -> None:
    now = [0.0]
    limiter = RequestLimiter(most=1, clock=lambda: now[0])
    Verify.value([limiter.allows("203.0.113.5") for _ in range(2)]).equals([True, False])

    now[0] = float(RequestLimiter.seconds)
    Verify.value(limiter.allows("203.0.113.5")).equals(expected=True)


def test_a_large_body_is_refused_before_it_is_read(closed_server: ServerClient) -> None:
    large = replace(WRITES[0], content=b"x" * (RequestGuard.most_bytes + 1))

    Verify.response(closed_server.send(large)).has_status(413)


@pytest.mark.parametrize("content", [b"{", b"[" * 100_000, b"\xff", b'{"title": "\\ud800"}'])
def test_unreadable_data_is_refused(server: ServerClient, content: bytes) -> None:
    answer = server.send(replace(WRITES[0], content=content, token=OWNER_TOKEN))

    Verify.items((400, 422)).includes(answer.status)


@pytest.mark.parametrize("fields", INVALID_FIELDS, ids=lambda fields: next(iter(fields)))
def test_invalid_fields_are_refused_and_not_repeated(
    server: ServerClient, fields: dict[str, object]
) -> None:
    data = {**CASE, **fields}
    answer = server.send(replace(WRITES[0], data=data, token=OWNER_TOKEN))  # type: ignore[arg-type]

    Verify.response(answer).has_status(422)
    Verify.items(answer.body).excludes("input")


@pytest.mark.parametrize("params", INVALID_SEARCHES, ids=str)
def test_invalid_searches_are_refused(server: ServerClient, params: dict[str, str | int]) -> None:
    Verify.response(server.send(replace(READ_CASES, params=params))).has_status(422)


@pytest.mark.parametrize("text", HOSTILE_TEXTS)
def test_hostile_search_text_is_only_text(server: ServerClient, text: str) -> None:
    token = OWNER_TOKEN
    case = {**CASE, "title": text}
    for data in (CASE, case):
        Verify.response(server.send(replace(WRITES[0], data=data, token=token))).has_status(201)

    params = {"search": text, "page_name": "made-up"}
    found = server.send(replace(READ_CASES, params=params))
    Verify.response(found).has_status(200)
    Verify.value(found.json()["total"], Check.TOTAL).equals(1)  # type: ignore[index]


def test_every_answer_protects_the_browser(server: ServerClient) -> None:
    public = server.send(READ_CASES).headers
    private = server.send(replace(READ_CASES, token=OWNER_TOKEN)).headers

    Verify.items(public["cache-control"]).includes("s-maxage")
    Verify.value(private["cache-control"], Check.HEADERS).equals("no-store")
    for headers in (public, private):
        Verify.value(headers["x-content-type-options"], Check.HEADERS).equals("nosniff")
        Verify.items(headers["content-security-policy"]).includes("default-src 'none'")


@pytest.mark.parametrize("url", LOCAL_DATABASES)
def test_recognises_a_database_on_this_computer(url: str) -> None:
    Verify.value(PostgresDatabase.is_local(url)).equals(expected=True)


@pytest.mark.parametrize("url", OTHER_DATABASES)
def test_does_not_mistake_another_database_for_a_local_one(url: str) -> None:
    Verify.value(PostgresDatabase.is_local(url)).equals(expected=False)
