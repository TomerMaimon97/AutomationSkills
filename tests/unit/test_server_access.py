"""Tests that Test Runner refuses the wrong people and hostile requests."""

from contextlib import AbstractContextManager
from dataclasses import replace

import pytest

from resources.messages import Check, Failure, ServerMessage
from resources.names import ServerPath
from resources.test_data.server import (
    ADDRESS_HEADER,
    AUDIENCE,
    CASE,
    HOSTILE_TEXTS,
    INVALID_FIELDS,
    INVALID_SEARCHES,
    ISSUER,
    LOCAL_DATABASES,
    OTHER_DATABASES,
    OWNER,
    STRANGER,
    WRITES,
    unsigned_token,
)
from test_runner.server.app import create_app
from test_runner.server.limits import RequestGuard, RequestLimiter
from test_runner.server.types.services import Services
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.integrations.jwt_utils.jwt_issuer import JwtIssuer
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.types.server import ServerRequest
from utilities.verifications import ItemsVerifier, ResponseVerifier, ValueVerifier

READ_CASES = ServerRequest(method="GET", path=ServerPath.CASES)
READ_ME = ServerRequest(method="GET", path=ServerPath.ME)


def no_database() -> AbstractContextManager[PostgresDatabase]:
    """Fail as a database that does not answer."""
    raise ConnectionError(Failure.NO_DATABASE.format(problem=ISSUER))


@pytest.fixture
def closed_server(issuer: JwtIssuer) -> ServerClient:
    """Start a server whose database never answers, so refusals must come first."""
    services = Services(connect=no_database, verifier=issuer.verifier(), owner_id=OWNER)
    return ServerClient(create_app(services))


@pytest.mark.parametrize("request_", WRITES, ids=lambda item: f"{item.method} {item.path}")
def test_only_the_owner_can_write(
    closed_server: ServerClient, issuer: JwtIssuer, request_: ServerRequest
) -> None:
    ResponseVerifier(closed_server.send(request_)).has_status(401)
    stranger = replace(request_, token=issuer.token(STRANGER))
    ResponseVerifier(closed_server.send(stranger)).has_status(403)


def test_forged_and_expired_tokens_are_refused(
    closed_server: ServerClient, issuer: JwtIssuer
) -> None:
    ResponseVerifier(closed_server.send(replace(READ_ME, token=issuer.token(OWNER)))).has_status(
        200
    )
    refused = {
        "expired": issuer.token(OWNER, seconds=-60),
        "another key": JwtIssuer(ISSUER, AUDIENCE).token(OWNER),
        "no signature": unsigned_token(OWNER),
        "changed": issuer.token(OWNER)[:-8] + "AAAAAAAA",
        "not a token": "abc",
    }
    for token in refused.values():
        ResponseVerifier(closed_server.send(replace(READ_ME, token=token))).has_status(401)


@pytest.mark.parametrize(
    ("issuer_name", "audience"), [(ISSUER + "/other", AUDIENCE), (ISSUER, "other")]
)
def test_tokens_for_another_service_are_refused(issuer_name: str, audience: str) -> None:
    issuer = JwtIssuer(issuer_name, audience)
    verifier = issuer.verifier()
    # The key is right, so only the issuer or the audience can be the reason.
    expecting_ours = type(verifier)(ISSUER, AUDIENCE, verifier.find_key)
    server = ServerClient(
        create_app(Services(connect=no_database, verifier=expecting_ours, owner_id=OWNER))
    )

    ResponseVerifier(server.send(replace(READ_ME, token=issuer.token(OWNER)))).has_status(401)


def test_nobody_can_write_when_no_owner_is_set(issuer: JwtIssuer) -> None:
    server = ServerClient(create_app(Services(connect=no_database, verifier=issuer.verifier())))

    for user_id in (OWNER, ""):
        answer = server.send(replace(WRITES[0], token=issuer.token(user_id)))
        ItemsVerifier((401, 403)).includes(answer.status)


def test_a_failing_database_reveals_nothing(closed_server: ServerClient) -> None:
    answer = closed_server.send(READ_CASES)

    ResponseVerifier(answer).has_status(503)
    ValueVerifier(answer.json(), Check.ANSWER).equals({"detail": ServerMessage.UNAVAILABLE})


def test_too_many_requests_from_one_address_are_refused() -> None:
    services = Services(connect=no_database, address_header=ADDRESS_HEADER)
    server = ServerClient(create_app(services, RequestLimiter(most=2)))
    sign_in = ServerRequest(method="GET", path=ServerPath.SIGN_IN)

    # The last part of an IPv6 address is free to choose, so it must not help.
    statuses = [
        server.send(replace(sign_in, headers={ADDRESS_HEADER: f"2001:db8::{part}"})).status
        for part in (1, 2, 3)
    ]
    ValueVerifier(statuses, Check.ANSWER).equals([200, 200, 429])
    other = server.send(replace(sign_in, headers={ADDRESS_HEADER: "203.0.113.5"}))
    ResponseVerifier(other).has_status(200)


def test_the_request_count_starts_again_and_stays_small() -> None:
    now = [0.0]
    limiter = RequestLimiter(most=1, clock=lambda: now[0])
    ValueVerifier([limiter.allows("203.0.113.5") for _ in range(2)]).equals([True, False])

    now[0] = float(RequestLimiter.seconds)
    ValueVerifier(limiter.allows("203.0.113.5")).equals(expected=True)


def test_a_large_body_is_refused_before_it_is_read(closed_server: ServerClient) -> None:
    large = replace(WRITES[0], content=b"x" * (RequestGuard.most_bytes + 1))

    ResponseVerifier(closed_server.send(large)).has_status(413)


@pytest.mark.parametrize("content", [b"{", b"[" * 100_000, b"\xff", b'{"title": "\\ud800"}'])
def test_unreadable_data_is_refused(
    server: ServerClient, issuer: JwtIssuer, content: bytes
) -> None:
    answer = server.send(replace(WRITES[0], content=content, token=issuer.token(OWNER)))

    ItemsVerifier((400, 422)).includes(answer.status)


@pytest.mark.parametrize("fields", INVALID_FIELDS, ids=lambda fields: next(iter(fields)))
def test_invalid_fields_are_refused_and_not_repeated(
    server: ServerClient, issuer: JwtIssuer, fields: dict[str, object]
) -> None:
    data = {**CASE, **fields}
    answer = server.send(replace(WRITES[0], data=data, token=issuer.token(OWNER)))  # type: ignore[arg-type]

    ResponseVerifier(answer).has_status(422)
    ItemsVerifier(answer.body).excludes("input")


@pytest.mark.parametrize("params", INVALID_SEARCHES, ids=str)
def test_invalid_searches_are_refused(server: ServerClient, params: dict[str, str | int]) -> None:
    ResponseVerifier(server.send(replace(READ_CASES, params=params))).has_status(422)


@pytest.mark.parametrize("text", HOSTILE_TEXTS)
def test_hostile_search_text_is_only_text(
    server: ServerClient, issuer: JwtIssuer, text: str
) -> None:
    token = issuer.token(OWNER)
    case = {**CASE, "title": text}
    for data in (CASE, case):
        ResponseVerifier(server.send(replace(WRITES[0], data=data, token=token))).has_status(201)

    params = {"search": text, "page_name": "made-up"}
    found = server.send(replace(READ_CASES, params=params))
    ResponseVerifier(found).has_status(200)
    ValueVerifier(found.json()["total"], Check.TOTAL).equals(1)  # type: ignore[index]


def test_every_answer_protects_the_browser(server: ServerClient, issuer: JwtIssuer) -> None:
    public = server.send(READ_CASES).headers
    private = server.send(replace(READ_CASES, token=issuer.token(OWNER))).headers

    ItemsVerifier(public["cache-control"]).includes("s-maxage")
    ValueVerifier(private["cache-control"], Check.HEADERS).equals("no-store")
    for headers in (public, private):
        ValueVerifier(headers["x-content-type-options"], Check.HEADERS).equals("nosniff")
        ItemsVerifier(headers["content-security-policy"]).includes("default-src 'none'")


@pytest.mark.parametrize("url", LOCAL_DATABASES)
def test_recognises_a_database_on_this_computer(url: str) -> None:
    ValueVerifier(PostgresDatabase.is_local(url)).equals(expected=True)


@pytest.mark.parametrize("url", OTHER_DATABASES)
def test_does_not_mistake_another_database_for_a_local_one(url: str) -> None:
    ValueVerifier(PostgresDatabase.is_local(url)).equals(expected=False)
