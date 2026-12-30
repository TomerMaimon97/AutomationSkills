"""The MCP server for AI agents on this computer. It is not switched on.

An agent such as Claude Code or Codex would start it itself, with
``uv run python -m test_runner.mcp.local`` and DATABASE_URL. No agent is set up to do so,
and the online server never imports this file.
"""

import os
from typing import Final

from resources.messages import AgentMessage, ServerMessage
from resources.names import EnvironmentVariable
from test_runner.mcp.agent_tools import AgentTools
from utilities.integrations.mcp_utils.mcp_server import McpServer
from utilities.integrations.postgres_utils.postgres_database import PostgresDatabase
from utilities.integrations.postgres_utils.postgres_source import PostgresSource

NAME: Final = "test-runner"


class LocalMcpServer:
    """Builds the server. Whoever starts it may add records, so the database must be local.

    Raises:
        ValueError: If the database is on another computer.
    """

    def __init__(self, database: str) -> None:
        if not PostgresDatabase.is_local(database):
            name = EnvironmentVariable.DATABASE_URL
            raise ValueError(ServerMessage.LOCAL_ONLY.format(name=name))
        self._tools = AgentTools(PostgresSource(database))

    def server(self) -> McpServer:
        """Return the server with its tools."""
        server = McpServer(NAME, AgentMessage.INSTRUCTIONS)
        self._tools.add_to(server)
        return server


if __name__ == "__main__":
    LocalMcpServer(os.environ.get(EnvironmentVariable.DATABASE_URL, "")).server().run()
