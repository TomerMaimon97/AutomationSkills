"""Tests that the log holds nothing private and cannot be forged."""

import pytest

from resources.messages import Check
from resources.names import ServerPath
from resources.test_data.reports import LOGGED_SECRET, PRIVATE_VALUE, SECRET_WITH_LINE_BREAK
from resources.test_data.server import ADDRESS_HEADER, CLOSED_DATABASE, DATABASE_PROBLEM, VISITOR
from test_runner.server.app import create_app
from test_runner.server.types.services import Services
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.logger import Logger
from utilities.types.server import ServerRequest
from utilities.verifications.verify import Verify


def test_hides_secrets_and_stays_on_one_line(caplog: pytest.LogCaptureFixture) -> None:
    """A message with a secret and a line break is logged on one line, without the secret."""
    Logger.info(SECRET_WITH_LINE_BREAK)

    Verify.value(list(caplog.messages), Check.LOG).equals([LOGGED_SECRET])


def test_a_request_is_logged_without_its_visitor_or_query(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The log holds the path and status of a request, but not who asked or for what."""
    services = Services(
        connect=lambda: PostgresDatabase(CLOSED_DATABASE), address_header=ADDRESS_HEADER
    )
    ServerClient(create_app(services)).send(
        ServerRequest(
            method="GET",
            path=ServerPath.CASES,
            params={"search": PRIVATE_VALUE},
            headers={ADDRESS_HEADER: VISITOR},
        )
    )

    lines = list(caplog.messages)
    Verify.value(len(lines), Check.LOG).equals(2)
    Verify.items(lines[0]).includes(DATABASE_PROBLEM)
    Verify.items(lines[1]).includes(f"GET {ServerPath.CASES} -> 503")
    for private in (PRIVATE_VALUE, VISITOR, CLOSED_DATABASE):
        Verify.items("".join(lines)).excludes(private)
