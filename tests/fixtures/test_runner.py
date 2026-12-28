"""Fixtures for the Test Runner server and website."""

from contextlib import nullcontext

import pytest

from resources.test_data.server import (
    AUDIENCE,
    BE_THE_SERVER,
    EMPTY_TABLES,
    ISSUER,
    OWNER,
    UPLOAD_TOKEN,
)
from test_runner.server.app import create_app
from test_runner.server.storage.schema import Schema
from test_runner.server.types.services import Services
from utilities.integrations.fastapi_utils.fastapi_client import ServerClient
from utilities.integrations.jwt_utils.jwt_issuer import JwtIssuer
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase


@pytest.fixture
def issuer() -> JwtIssuer:
    """Issue tokens that the test's server accepts."""
    return JwtIssuer(ISSUER, AUDIENCE)


@pytest.fixture
def tables(database: PostgresDatabase) -> PostgresDatabase:
    """Return the database with the current tables, which look empty to this test only."""
    Schema(database).update()
    for statement in EMPTY_TABLES:
        database.execute(statement)
    database.execute(BE_THE_SERVER)
    return database


@pytest.fixture
def server(tables: PostgresDatabase, issuer: JwtIssuer) -> ServerClient:
    """Start a server inside the test. Its changes disappear with the test."""
    services = Services(
        connect=lambda: nullcontext(tables),
        verifier=issuer.verifier(),
        owner_id=OWNER,
        upload_token=UPLOAD_TOKEN,
    )
    return ServerClient(create_app(services))
