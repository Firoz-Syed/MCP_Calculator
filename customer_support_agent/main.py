import asyncio
import os

from .agent import CustomerSupportAgent
from .mcp_client import MCPClient


SERVER_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "customer_support",
        "server.py",
    )
)


async def main():

    print("=" * 60)
    print("CUSTOMER SUPPORT AGENT")
    print("=" * 60)

    print("\nMCP Server:")
    print(SERVER_PATH)

    client = MCPClient()

    try:

        await client.connect_to_server(SERVER_PATH)

        agent = CustomerSupportAgent(client)

        user_request = (
            "Find all customer support tickets."
            # "Find ticket 3, verify its details, "
            # "and mark it as resolved."
            # "Find syed's open support ticket about updated jobs, "
            # "verify that it is the correct ticket, "
            # "and mark it as resolved."
        )

        await agent.process_request(user_request)

    except Exception as e:

        print("\nERROR")
        print("=" * 60)
        print(type(e).__name__)
        print(str(e))

    finally:

        await client.cleanup()


if __name__ == "__main__":
    asyncio.run(main())