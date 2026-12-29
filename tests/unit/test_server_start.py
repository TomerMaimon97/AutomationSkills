"""Tests that only this computer has an owner, and that the server starts safely."""

import re
from dataclasses import replace
from itertools import product
from pathlib import Path

import pytest

from resources.messages import ServerMessage
from resources.names import ENCODING, INDEX_PAGE, OPTIONAL_SETTINGS, EnvironmentVariable, ServerPath
from resources.test_data.reports import PRIVATE_VALUE
from resources.test_data.server import (
    CLOSED_DATABASE,
    LOCAL_DATABASES,
    OTHER_DATABASES,
    OUTSIDE_FILE,
    SETTINGS,
    SITE_TEXT,
    UPLOAD_TOKEN,
    WRITES,
)
from test_runner.server.local import LocalServer
from test_runner.server.online import OnlineServer
from test_runner.server.types.services import LocalToken, SiteSettings
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.types.server import ServerRequest
from utilities.verifications.verify import Verify

LOCAL_SIGN_IN = ServerRequest(method="POST", path=ServerPath.LOCAL_SIGN_IN)
READ_SETTINGS = ServerRequest(method="GET", path=ServerPath.SETTINGS)


def test_local_sign_in_makes_you_the_owner_until_the_next_start() -> None:
    """The local sign-in gives an owner token, which stops working after a restart."""
    server, restarted = (ServerClient(LocalServer(CLOSED_DATABASE).app()) for _ in range(2))
    signed_in = Verify.response(server.send(LOCAL_SIGN_IN)).has_status(200).fits(LocalToken)
    write = replace(WRITES[0], token=signed_in.token)

    # The owner gets past the check of the token, and then the database does not answer.
    Verify.response(server.send(write)).has_status(503)
    Verify.response(restarted.send(write)).has_status(401)


def test_local_server_answers_only_to_this_computers_name() -> None:
    """The local server refuses requests that were sent to another name."""
    server = ServerClient(LocalServer(LOCAL_DATABASES[0]).app())
    # A hostile site can point its own name at this computer to read the token.
    answer = server.send(replace(LOCAL_SIGN_IN, headers={"Host": "attacker.example"}))

    Verify.response(answer).has_status(400)


@pytest.mark.parametrize("url", OTHER_DATABASES)
def test_local_server_refuses_another_database(url: str) -> None:
    """The local server does not start with a database on another computer."""
    message = ServerMessage.LOCAL_ONLY.format(name=EnvironmentVariable.DATABASE_URL)
    with pytest.raises(ValueError, match=re.escape(message)):
        LocalServer(url)


@pytest.mark.parametrize("path", ["/", "/cases", "/bugs/HOME-DEFECT-01/edit"])
def test_every_page_address_opens_the_site_with_the_online_policy(
    tmp_path: Path, path: str
) -> None:
    """Every page address opens the website, with the same security policy as online."""
    (tmp_path / INDEX_PAGE).write_text(SITE_TEXT, encoding=ENCODING)
    server = ServerClient(LocalServer(LOCAL_DATABASES[0], tmp_path).app())
    answer = server.send(ServerRequest(method="GET", path=path))

    Verify.response(answer).has_status(200)
    Verify.value(answer.body).equals(SITE_TEXT)
    policy = answer.headers["content-security-policy"]
    for part in ("default-src 'self'", "script-src 'self'", "frame-ancestors 'none'"):
        Verify.items(policy.split("; ")).includes(part)


def test_unknown_api_addresses_and_files_outside_the_site_are_not_served(tmp_path: Path) -> None:
    """An unknown API address is not found, and files outside the website are never shown."""
    site = tmp_path / "site"
    site.mkdir()
    (site / INDEX_PAGE).write_text(SITE_TEXT, encoding=ENCODING)
    (tmp_path / OUTSIDE_FILE).write_text(OUTSIDE_FILE, encoding=ENCODING)
    server = ServerClient(LocalServer(LOCAL_DATABASES[0], site).app())

    unknown = server.send(ServerRequest(method="GET", path="/api/unknown"))
    Verify.response(unknown).has_status(404)
    outside = server.send(ServerRequest(method="GET", path=f"/%2e%2e/{OUTSIDE_FILE}"))
    Verify.items(outside.body).excludes(OUTSIDE_FILE)


def test_online_server_has_no_owner() -> None:
    """Online there is no local sign-in, and no token makes anyone the owner."""
    online = OnlineServer(SETTINGS)
    server = ServerClient(online.app())

    Verify.value(online.services.owner_token).equals("")
    Verify.response(server.send(LOCAL_SIGN_IN)).has_status(404)
    # The upload token adds runs, and is no owner of the cases and bugs.
    records = [write for write in WRITES if write.path != ServerPath.RUNS]
    for write, token in product(records, (UPLOAD_TOKEN, "made-up")):
        Verify.response(server.send(replace(write, token=token))).has_status(401)


@pytest.mark.parametrize("key", ["", PRIVATE_VALUE])
def test_the_assistant_needs_a_key_which_stays_on_the_server(key: str) -> None:
    """The AI is offered only with a key, and the key is never sent to the browser."""
    online = OnlineServer({**SETTINGS, EnvironmentVariable.OPENROUTER_KEY: key})
    Verify.value(online.services.writer is not None).equals(bool(key))
    for app in (online.app(), LocalServer(LOCAL_DATABASES[0], ai_key=key).app()):
        answer = ServerClient(app).send(READ_SETTINGS)
        has_assistant = Verify.response(answer).has_status(200).fits(SiteSettings).has_assistant
        Verify.value(has_assistant).equals(bool(key))
        if key:
            Verify.items(answer.body).excludes(key)


@pytest.mark.parametrize("name", sorted(set(EnvironmentVariable) - OPTIONAL_SETTINGS))
def test_online_server_does_not_start_with_a_missing_setting(name: str) -> None:
    """The online server does not start without a required setting, and names it."""
    settings = {key: value for key, value in SETTINGS.items() if key != name}
    with pytest.raises(ValueError, match=re.escape(ServerMessage.MISSING.format(name=name))):
        OnlineServer(settings)


def test_online_server_counts_by_the_address_from_vercel() -> None:
    """Online, visitors are counted by the address that Vercel reports."""
    Verify.value(OnlineServer(SETTINGS).services.address_header).equals("x-vercel-forwarded-for")
