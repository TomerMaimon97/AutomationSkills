"""MCP integration: offers functions of ours to an AI agent as tools."""

from collections.abc import Callable
from functools import wraps
from typing import Final

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

# Failures whose text we wrote ourselves. The agent learns nothing about any other.
EXPECTED: Final = (LookupError, ConnectionError)


class McpServer:
    """Serves tools to the one program that started it, and opens no port.

    The name, the docstring and the types of a function tell the agent how to use it.

    Example:
        server = McpServer("test-runner", "Reads test runs.")
        server.add_reader(list_runs)
        server.run()
    """

    def __init__(self, name: str, instructions: str) -> None:
        self._server = MCPServer(name, instructions=instructions, log_level="WARNING")

    def add_reader(self, tool: Callable[..., object]) -> None:
        """Offer a tool that changes nothing."""
        self._add(tool, ToolAnnotations(read_only_hint=True, open_world_hint=False))

    def add_writer(self, tool: Callable[..., object]) -> None:
        """Offer a tool that adds something, for which an agent should ask permission."""
        self._add(
            tool,
            ToolAnnotations(
                read_only_hint=False,
                destructive_hint=False,
                idempotent_hint=False,
                open_world_hint=False,
            ),
        )

    def run(self) -> None:
        """Answer the program that started this one, until it stops."""
        self._server.run("stdio")

    def _add(self, tool: Callable[..., object], annotations: ToolAnnotations) -> None:
        @wraps(tool)
        def safe(*args: object, **kwargs: object) -> object:
            try:
                return tool(*args, **kwargs)
            except EXPECTED as error:
                raise ToolError(str(error)) from error

        # The answer as text only, because a second, structured copy would double its length.
        self._server.add_tool(safe, annotations=annotations, structured_output=False)
