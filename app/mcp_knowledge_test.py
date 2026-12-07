import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "app.mcp_servers.project_server"
        ]
    )

    async with Client(server_params) as client:

        tools = await client.list_tools()

        for tool in tools.tools:
            print("Tool name:", tool.name)
            print("Description:", tool.description)

        result = await client.call_tool(
            "search_project_knowledge",
            {
                "query": "Who built the pyramids of Egypt?"
            }
        )

        if result.is_error:
            print("Tool execution failed:", result.content)
        else:
            print("\nRetrieved knowledge:")
            print(result.structured_content["result"])


if __name__ == "__main__":
    asyncio.run(main())