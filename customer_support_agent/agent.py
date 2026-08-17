import os
from typing import Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from .mcp_client import MCPClient
from .prompts import SYSTEM_PROMPT


load_dotenv()


class CustomerSupportAgent:

    def __init__(self, mcp_client: MCPClient):
        self.mcp_client = mcp_client

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                "GROQ_API_KEY is not set in the .env file."
            )

        self.llm = ChatGroq(
            api_key=api_key,
            model="llama-3.3-70b-versatile",
            temperature=0,
        )

    async def get_tools(self):
        return await self.mcp_client.list_tools()

    def convert_mcp_tools_to_llm_tools(
        self,
        mcp_tools,
    ) -> list[dict[str, Any]]:

        tools = []

        for tool in mcp_tools:
            tools.append(
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema,
                    },
                }
            )

        return tools

    async def process_request(self, user_request: str):

        mcp_tools = await self.get_tools()

        llm_tools = self.convert_mcp_tools_to_llm_tools(
            mcp_tools
        )

        llm = self.llm.bind_tools(llm_tools)

        messages = [
            (
                "system",
                SYSTEM_PROMPT,
            ),
            (
                "human",
                user_request,
            ),
        ]

        print("\nUSER REQUEST")
        print("=" * 60)
        print(user_request)

        # --------------------------------------------------
        # AGENT LOOP
        # --------------------------------------------------

        while True:

            response = await llm.ainvoke(messages)

            # Add LLM response to conversation
            messages.append(response)

            tool_calls = getattr(
                response,
                "tool_calls",
                [],
            )

            # No more tools required
            if not tool_calls:
                break

            # Execute every tool requested by the LLM
            for tool_call in tool_calls:

                tool_name = tool_call["name"]
                arguments = tool_call["args"]

                print("\nLLM SELECTED MCP TOOL")
                print("=" * 60)

                print(f"Tool: {tool_name}")
                print(f"Arguments: {arguments}")

                # Execute MCP tool
                result = await self.mcp_client.call_tool(
                    tool_name,
                    arguments,
                )

                print("\nMCP TOOL EXECUTED")
                print("=" * 60)

                print(result)

                # Send result back to LLM
                messages.append(
                    {
                        "role": "tool",
                        "content": str(result),
                        "tool_call_id": tool_call["id"],
                    }
                )

        print("\nFINAL AGENT RESPONSE")
        print("=" * 60)
        print(response.content)

        return response.content