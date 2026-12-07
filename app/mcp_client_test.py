import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "app.mcp_servers.calculator_server"
        ]
    )

    async with Client(server_params) as client:

        tools = await client.list_tools()

        for tool in tools.tools:
            print("\nTool name:", tool.name)
            print("Description:", tool.description)
            print("Input schema:", tool.input_schema)

        addition_result = await client.call_tool(
            "add",
            {"a": 10, "b": 20}
        )


        multiplication_result = await client.call_tool(
                "multiply",
                {"a": 5, "b": 4}
            )
    
        print(
            "\nAddition result:",
            addition_result.structured_content["result"]
        )

        print(
            "Multiplication result:",
            multiplication_result.structured_content["result"]
        )
    


if __name__ == "__main__":
    asyncio.run(main())