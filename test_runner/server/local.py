"""Starts the server on this computer: ``uv run python -m test_runner.server.local [port]``.

Anyone who can open it is the owner, so it accepts only a local database and only
requests to this computer's own name. The online server never imports this file.
"""

import os
import sys
from pathlib import Path
from typing import Final

import uvicorn
from fastapi import FastAPI
from starlette.middleware.trustedhost import TrustedHostMiddleware

from resources.messages import ServerMessage
from resources.names import LOCAL_HOSTS, EnvironmentVariable, ServerPath
from test_runner.server.app import create_app
from test_runner.server.request_limiter import RequestLimiter
from test_runner.server.types.services import LocalToken, Services, SignIn
from test_runner.server.website import BUILT_SITE, Website
from utilities.integrations.gemini_utils.gemini_client import GeminiClient
from utilities.integrations.jwt_utils.jwt_issuer import JwtIssuer
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.logger import Logger

HOST: Final = "127.0.0.1"
PORT: Final = 8000
OWNER: Final = "local-owner"
# Here the server also sends the website's files, and parallel tests share one address.
MOST_REQUESTS: Final = 20_000


class LocalServer:
    """Builds the server with a sign-in that needs no account."""

    def __init__(self, database: str, site: Path = BUILT_SITE, gemini_key: str = "") -> None:
        if not PostgresDatabase.is_local(database):
            name = EnvironmentVariable.DATABASE_URL
            raise ValueError(ServerMessage.LOCAL_ONLY.format(name=name))
        self._site = site
        self._issuer = JwtIssuer(HOST, OWNER)
        self._services = Services(
            connect=lambda: PostgresDatabase(database),
            verifier=self._issuer.verifier(),
            owner_id=OWNER,
            sign_in=SignIn(is_local=True, has_assistant=bool(gemini_key)),
            writer=GeminiClient(gemini_key) if gemini_key else None,
            visitor_key=gemini_key,
        )

    def app(self) -> FastAPI:
        """Return the server."""
        app = create_app(self._services, RequestLimiter(MOST_REQUESTS))

        @app.post(ServerPath.LOCAL_SIGN_IN)
        def sign_in() -> LocalToken:
            return LocalToken(token=self._issuer.token(OWNER))

        app.mount("/", Website(self._site))
        app.add_middleware(TrustedHostMiddleware, allowed_hosts=sorted(LOCAL_HOSTS))
        return app


if __name__ == "__main__":
    Logger.start()
    address = os.environ.get(EnvironmentVariable.DATABASE_URL, "")
    server = LocalServer(address, gemini_key=os.environ.get(EnvironmentVariable.GEMINI_API_KEY, ""))
    port = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    # Our own log already shows each request.
    uvicorn.run(server.app(), host=HOST, port=port, access_log=False)
