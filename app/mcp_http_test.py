import asyncio

from mcp import Client


async def main():

    async with Client(
        "http://127.0.0.1:8000/mcp"
    ) as client:

        resources = await client.list_resources()

        for resource in resources.resources:

            print("\nResource URI:", resource.uri)
            print("Name:", resource.name)

        result = await client.read_resource(
            "project://standards/coding"
        )

        print("\nResource content:")
        print(result.contents[0].text)

        result = await client.read_resource(
            "project://standards/testing"
        )
        
        print("\nResource content:")
        print(result.contents[0].text)

        prompts = await client.list_prompts()
    
        for prompt in prompts.prompts:
            print("\nPrompt name:", prompt.name)
            print("Description:", prompt.description)

        result = await client.get_prompt(
            "review_python_code",
            {
                "code": "def add(a, b): return a + b"
            }
        )
        print("\nRendered prompt:")
        for message in result.messages:
            print(message.content.text) 


if __name__ == "__main__":
    asyncio.run(main())