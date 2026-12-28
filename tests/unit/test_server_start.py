"""Tests that signing in without Supabase is possible only on this computer."""

import re
from dataclasses import replace

import pytest

from resources.messages import Check, ServerMessage
from resources.names import EnvironmentVariable, ServerPath
from resources.test_data.server import (
    LOCAL_DATABASES,
    OTHER_DATABASES,
    OWNER,
    SETTINGS,
)
from test_runner.server.local import LocalServer
from test_runner.server.online import OnlineServer
from test_runner.server.types.services import LocalToken, SignIn, Visitor
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.types.server import ServerRequest
from utilities.verifications import ResponseVerifier, ValueVerifier

LOCAL_SIGN_IN = ServerRequest(method="POST", path=ServerPath.LOCAL_SIGN_IN)
READ_ME = ServerRequest(method="GET", path=ServerPath.ME)
READ_SIGN_IN = ServerRequest(method="GET", path=ServerPath.SIGN_IN)


def test_local_sign_in_makes_you_the_owner() -> None:
    server = ServerClient(LocalServer(LOCAL_DATABASES[0]).app())
    signed_in = ResponseVerifier(server.send(LOCAL_SIGN_IN)).has_status(200).fits(LocalToken)

    visitor = server.send(replace(READ_ME, token=signed_in.token))
    ValueVerifier(ResponseVerifier(visitor).has_status(200).fits(Visitor)).equals(
        Visitor(can_edit=True)
    )


def test_local_server_answers_only_to_this_computers_name() -> None:
    server = ServerClient(LocalServer(LOCAL_DATABASES[0]).app())
    # A hostile site can point its own name at this computer to read the token.
    answer = server.send(replace(LOCAL_SIGN_IN, headers={"Host": "attacker.example"}))

    ResponseVerifier(answer).has_status(400)


@pytest.mark.parametrize("url", OTHER_DATABASES)
def test_local_server_refuses_another_database(url: str) -> None:
    message = ServerMessage.LOCAL_ONLY.format(name=EnvironmentVariable.DATABASE_URL)
    with pytest.raises(ValueError, match=re.escape(message)):
        LocalServer(url)


def test_online_server_has_no_local_sign_in() -> None:
    server = ServerClient(OnlineServer(SETTINGS).app())

    ResponseVerifier(server.send(LOCAL_SIGN_IN)).has_status(404)
    sign_in = ResponseVerifier(server.send(READ_SIGN_IN)).has_status(200).fits(SignIn)
    ValueVerifier(sign_in, Check.ANSWER).equals(
        SignIn(
            url=SETTINGS[EnvironmentVariable.SUPABASE_URL],
            key=SETTINGS[EnvironmentVariable.SUPABASE_KEY],
        )
    )


@pytest.mark.parametrize("name", list(EnvironmentVariable))
def test_online_server_does_not_start_with_a_missing_setting(name: str) -> None:
    settings = {key: value for key, value in SETTINGS.items() if key != name}
    with pytest.raises(ValueError, match=re.escape(ServerMessage.MISSING.format(name=name))):
        OnlineServer(settings)


def test_online_server_never_publishes_a_secret_key() -> None:
    secret = {**SETTINGS, EnvironmentVariable.SUPABASE_KEY: "sb_secret_made-up"}
    with pytest.raises(ValueError, match=re.escape(ServerMessage.PUBLISHABLE_KEY)):
        OnlineServer(secret)


def test_online_server_counts_by_the_address_from_vercel() -> None:
    ValueVerifier(OnlineServer(SETTINGS).services.address_header).equals("x-vercel-forwarded-for")
    ValueVerifier(OnlineServer(SETTINGS).services.owner_id).equals(OWNER)
