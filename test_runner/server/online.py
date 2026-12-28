"""The server as it runs online, with Supabase."""

from collections.abc import Mapping
from typing import Final

from fastapi import FastAPI

from resources.messages import ServerMessage
from resources.names import OPTIONAL_SETTINGS, EnvironmentVariable
from test_runner.server.app import create_app
from test_runner.server.types.services import Services, SignIn
from utilities.integrations.gemini_utils.gemini_client import GeminiClient
from utilities.integrations.jwt_utils.jwt_verifier import JwtVerifier
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

ISSUER_PATH: Final = "/auth/v1"
AUDIENCE: Final = "authenticated"
PUBLIC_KEY: Final = "sb_publishable_"
SHORTEST_TOKEN: Final = 32
# Vercel sets this header itself, so a visitor cannot choose their address.
ADDRESS_HEADER: Final = "x-vercel-forwarded-for"


class OnlineServer:
    """Checks the settings and builds the server. It does not start with a wrong one.

    Raises:
        ValueError: If a setting is missing or would expose a secret.
    """

    def __init__(self, settings: Mapping[str, str]) -> None:
        for name in EnvironmentVariable:
            if not settings.get(name) and name not in OPTIONAL_SETTINGS:
                raise ValueError(ServerMessage.MISSING.format(name=name))
        key = settings[EnvironmentVariable.SUPABASE_KEY]
        if not key.startswith(PUBLIC_KEY):
            raise ValueError(ServerMessage.PUBLISHABLE_KEY)
        upload_token = settings.get(EnvironmentVariable.UPLOAD_TOKEN, "")
        if upload_token and len(upload_token) < SHORTEST_TOKEN:
            name = EnvironmentVariable.UPLOAD_TOKEN
            raise ValueError(ServerMessage.TOO_SHORT.format(name=name, least=SHORTEST_TOKEN))
        gemini_key = settings.get(EnvironmentVariable.GEMINI_API_KEY, "")
        database = settings[EnvironmentVariable.DATABASE_URL]
        supabase = settings[EnvironmentVariable.SUPABASE_URL].rstrip("/")
        self.services = Services(
            connect=lambda: PostgresDatabase(database),
            verifier=JwtVerifier.from_issuer(supabase + ISSUER_PATH, AUDIENCE),
            owner_id=settings[EnvironmentVariable.OWNER_ID],
            upload_token=upload_token,
            writer=GeminiClient(gemini_key) if gemini_key else None,
            visitor_key=gemini_key,
            sign_in=SignIn(url=supabase, key=key, has_assistant=bool(gemini_key)),
            address_header=ADDRESS_HEADER,
        )

    def app(self) -> FastAPI:
        """Return the server."""
        return create_app(self.services)
