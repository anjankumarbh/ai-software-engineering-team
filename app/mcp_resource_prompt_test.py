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

        resources = await client.list_resources()

        for resource in resources.resources:
            print("\nResource URI:", resource.uri)
            print("Name:", resource.name)

        resource_result = await client.read_resource(
            "project://standards/coding"
        )
        print("\nResource content:")
        print(resource_result.contents[0].text)



        resource_result = await client.read_resource(
            "project://standards/testing"
        )
        print("\nResource content:")
        print(resource_result.contents[0].text)



        prompts = await client.list_prompts()

        for prompt in prompts.prompts:
            print("\nPrompt name:", prompt.name)
            print("Description:", prompt.description)

        prompt_result = await client.get_prompt(
            "review_python_code",
            {
                "code": "def add(a, b): return a + b"
            }
        )

        print("\nRendered prompt:")

        for message in prompt_result.messages:
            print(message.content.text)


if __name__ == "__main__":
    asyncio.run(main())