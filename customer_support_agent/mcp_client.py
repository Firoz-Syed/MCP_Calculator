from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPClient:
    """
    MCP client responsible for connecting to the
    Customer Support MCP server and accessing its tools.
    """

    def __init__(self):
        self.session: ClientSession | None = None
        self.exit_stack = AsyncExitStack()

    async def connect_to_server(self, server_script: str):
        """
        Connect to the Customer Support MCP server.
        """

        server_params = StdioServerParameters(
            command="uv",
            args=[
                "run",
                "mcp",
                "run",
                server_script,
            ],
            env=None,
        )

        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )

        self.stdio, self.write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )

        await self.session.initialize()

        response = await self.session.list_tools()

        print("\nConnected to MCP server.")
        print("Available tools:")

        for tool in response.tools:
            print(f"- {tool.name}")

    async def list_tools(self):
        """
        Return the tools exposed by the MCP server.
        """

        if self.session is None:
            raise RuntimeError("MCP client is not connected.")

        response = await self.session.list_tools()

        return response.tools

    async def call_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
    ):
        """
        Execute an MCP tool.
        """

        if self.session is None:
            raise RuntimeError("MCP client is not connected.")

        return await self.session.call_tool(
            tool_name,
            arguments,
        )

    async def cleanup(self):
        """
        Close MCP connection and resources.
        """

        await self.exit_stack.aclose()