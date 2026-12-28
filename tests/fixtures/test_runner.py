"""Fixtures for the Test Runner server and website."""

from contextlib import nullcontext

import pytest

from resources.test_data.server import AUDIENCE, ISSUER, OWNER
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
    """Return the database with the current tables."""
    Schema(database).update()
    return database


@pytest.fixture
def server(tables: PostgresDatabase, issuer: JwtIssuer) -> ServerClient:
    """Start a server inside the test. Its changes disappear with the test."""
    services = Services(
        connect=lambda: nullcontext(tables), verifier=issuer.verifier(), owner_id=OWNER
    )
    return ServerClient(create_app(services))
