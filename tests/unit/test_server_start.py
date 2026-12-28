"""Tests that signing in without Supabase is possible only on this computer."""

import re
from dataclasses import replace
from pathlib import Path

import pytest

from resources.messages import Check, ServerMessage
from resources.names import ENCODING, INDEX_PAGE, OPTIONAL_SETTINGS, EnvironmentVariable, ServerPath
from resources.test_data.reports import PRIVATE_VALUE
from resources.test_data.server import (
    LOCAL_DATABASES,
    OTHER_DATABASES,
    OUTSIDE_FILE,
    OWNER,
    SETTINGS,
    SITE_TEXT,
)
from test_runner.server.local import LocalServer
from test_runner.server.online import OnlineServer
from test_runner.server.types.services import LocalToken, SignIn, Visitor
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.types.server import ServerRequest
from utilities.verifications.verify import Verify

LOCAL_SIGN_IN = ServerRequest(method="POST", path=ServerPath.LOCAL_SIGN_IN)
READ_ME = ServerRequest(method="GET", path=ServerPath.ME)
READ_SIGN_IN = ServerRequest(method="GET", path=ServerPath.SIGN_IN)


def test_local_sign_in_makes_you_the_owner() -> None:
    server = ServerClient(LocalServer(LOCAL_DATABASES[0]).app())
    signed_in = Verify.response(server.send(LOCAL_SIGN_IN)).has_status(200).fits(LocalToken)

    visitor = server.send(replace(READ_ME, token=signed_in.token))
    Verify.value(Verify.response(visitor).has_status(200).fits(Visitor)).equals(
        Visitor(can_edit=True)
    )


def test_local_server_answers_only_to_this_computers_name() -> None:
    server = ServerClient(LocalServer(LOCAL_DATABASES[0]).app())
    # A hostile site can point its own name at this computer to read the token.
    answer = server.send(replace(LOCAL_SIGN_IN, headers={"Host": "attacker.example"}))

    Verify.response(answer).has_status(400)


@pytest.mark.parametrize("url", OTHER_DATABASES)
def test_local_server_refuses_another_database(url: str) -> None:
    message = ServerMessage.LOCAL_ONLY.format(name=EnvironmentVariable.DATABASE_URL)
    with pytest.raises(ValueError, match=re.escape(message)):
        LocalServer(url)


@pytest.mark.parametrize("path", ["/", "/cases", "/bugs/HOME-DEFECT-01/edit"])
def test_every_page_address_opens_the_site_with_the_online_policy(
    tmp_path: Path, path: str
) -> None:
    (tmp_path / INDEX_PAGE).write_text(SITE_TEXT, encoding=ENCODING)
    server = ServerClient(LocalServer(LOCAL_DATABASES[0], tmp_path).app())
    answer = server.send(ServerRequest(method="GET", path=path))

    Verify.response(answer).has_status(200)
    Verify.value(answer.body).equals(SITE_TEXT)
    policy = answer.headers["content-security-policy"]
    for part in ("default-src 'self'", "script-src 'self'", "frame-ancestors 'none'"):
        Verify.items(policy.split("; ")).includes(part)


def test_unknown_api_addresses_and_files_outside_the_site_are_not_served(tmp_path: Path) -> None:
    site = tmp_path / "site"
    site.mkdir()
    (site / INDEX_PAGE).write_text(SITE_TEXT, encoding=ENCODING)
    (tmp_path / OUTSIDE_FILE).write_text(OUTSIDE_FILE, encoding=ENCODING)
    server = ServerClient(LocalServer(LOCAL_DATABASES[0], site).app())

    unknown = server.send(ServerRequest(method="GET", path="/api/unknown"))
    Verify.response(unknown).has_status(404)
    outside = server.send(ServerRequest(method="GET", path=f"/%2e%2e/{OUTSIDE_FILE}"))
    Verify.items(outside.body).excludes(OUTSIDE_FILE)


def test_online_server_has_no_local_sign_in() -> None:
    server = ServerClient(OnlineServer(SETTINGS).app())

    Verify.response(server.send(LOCAL_SIGN_IN)).has_status(404)
    sign_in = Verify.response(server.send(READ_SIGN_IN)).has_status(200).fits(SignIn)
    Verify.value(sign_in, Check.ANSWER).equals(
        SignIn(
            url=SETTINGS[EnvironmentVariable.SUPABASE_URL],
            key=SETTINGS[EnvironmentVariable.SUPABASE_KEY],
        )
    )


@pytest.mark.parametrize("key", ["", PRIVATE_VALUE])
def test_the_assistant_needs_a_key_which_stays_on_the_server(key: str) -> None:
    online = OnlineServer({**SETTINGS, EnvironmentVariable.GEMINI_API_KEY: key})
    Verify.value(online.services.writer is not None).equals(bool(key))
    for app in (online.app(), LocalServer(LOCAL_DATABASES[0], gemini_key=key).app()):
        answer = ServerClient(app).send(READ_SIGN_IN)
        has_assistant = Verify.response(answer).has_status(200).fits(SignIn).has_assistant
        Verify.value(has_assistant).equals(bool(key))
        if key:
            Verify.items(answer.body).excludes(key)


@pytest.mark.parametrize("name", sorted(set(EnvironmentVariable) - OPTIONAL_SETTINGS))
def test_online_server_does_not_start_with_a_missing_setting(name: str) -> None:
    settings = {key: value for key, value in SETTINGS.items() if key != name}
    with pytest.raises(ValueError, match=re.escape(ServerMessage.MISSING.format(name=name))):
        OnlineServer(settings)


def test_online_server_never_publishes_a_secret_key() -> None:
    secret = {**SETTINGS, EnvironmentVariable.SUPABASE_KEY: "sb_secret_made-up"}
    with pytest.raises(ValueError, match=re.escape(ServerMessage.PUBLISHABLE_KEY)):
        OnlineServer(secret)


def test_online_server_counts_by_the_address_from_vercel() -> None:
    Verify.value(OnlineServer(SETTINGS).services.address_header).equals("x-vercel-forwarded-for")
    Verify.value(OnlineServer(SETTINGS).services.owner_id).equals(OWNER)
