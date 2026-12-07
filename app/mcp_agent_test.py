import asyncio
import sys

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain.mcp import MCPAdapter


load_dotenv()


async def main():

    config = {
        "mcpServers": {
            "calculator": {
                "command": sys.executable,
                "args": [
                    "-m",
                    "app.mcp_servers.calculator_server"
                ]
            }
        }
    }

    async with MCPAdapter(config) as adapter:

        tools = await adapter.list_tools()

        model = ChatOpenAI(
            model="gpt-5.6-luna",
            use_responses_api=True
        )

        agent = create_agent(
            model=model,
            tools=tools,
            system_prompt=(
                "You are a calculator assistant. "
                "Use the available tools to perform "
                "arithmetic calculations."
            )
        )

        result = await agent.ainvoke({
            "messages": [
                {
                    "role": "user",
                    "content": "Add 12 and 18, then multiply the result by 5."
                }
            ]
        })

        for message in result["messages"]:

            if message.type == "human":

                print("\nUser:", message.text)

            elif message.type == "ai":

                for tool_call in message.tool_calls:

                    print("\nSelected tool:", tool_call["name"])

                    print("Arguments:", tool_call["args"])

                if message.text:
                    print("\nAI response:", message.text)

            elif message.type == "tool":

                print("\nTool executed:", message.name)

                print("Tool result:", message.text)


if __name__ == "__main__":
    asyncio.run(main())