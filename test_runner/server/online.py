"""The server as it runs online, where everyone can change test cases and bugs."""

from collections.abc import Mapping
from typing import Final

from fastapi import FastAPI

from resources.messages import ServerMessage
from resources.names import OPTIONAL_SETTINGS, EnvironmentVariable
from test_runner.server.app import create_app
from test_runner.server.types.services import Services
from utilities.integrations.openrouter_utils.openrouter_client import OpenRouterClient
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase

SHORTEST_TOKEN: Final = 32
# Vercel sets this header itself, so a visitor cannot choose their address.
ADDRESS_HEADER: Final = "x-vercel-forwarded-for"


class OnlineServer:
    """Checks the settings and builds the server. It does not start with a wrong one.

    Raises:
        ValueError: If a setting is missing or too short.
    """

    def __init__(self, settings: Mapping[str, str]) -> None:
        for name in EnvironmentVariable:
            if not settings.get(name) and name not in OPTIONAL_SETTINGS:
                raise ValueError(ServerMessage.MISSING.format(name=name))
        upload_token = settings.get(EnvironmentVariable.UPLOAD_TOKEN, "")
        if upload_token and len(upload_token) < SHORTEST_TOKEN:
            name = EnvironmentVariable.UPLOAD_TOKEN
            raise ValueError(ServerMessage.TOO_SHORT.format(name=name, least=SHORTEST_TOKEN))
        ai_key = settings.get(EnvironmentVariable.OPENROUTER_KEY, "")
        database = settings[EnvironmentVariable.DATABASE_URL]
        self.services = Services(
            connect=lambda: PostgresDatabase(database),
            upload_token=upload_token,
            writer=OpenRouterClient(ai_key) if ai_key else None,
            # Without the AI, another secret keeps the hashes impossible to guess back.
            visitor_key=ai_key or database,
            address_header=ADDRESS_HEADER,
        )

    def app(self) -> FastAPI:
        """Return the server."""
        return create_app(self.services)
