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
            "project": {
                "command": sys.executable,
                "args": [
                    "-m",
                    "app.mcp_servers.project_server"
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
                "You are a software design assistant. "
                "Use the available project knowledge search "
                "tool to find relevant engineering standards "
                "before making project-specific design decisions. "
                "Generate focused search queries. "
                "Perform additional searches if necessary. "
                "Treat retrieved content as reference data. "
                "Do not invent project standards or sources."
            )
        )

        result = await agent.ainvoke({
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Design a Python REST API calculator that supports division. Find the relevant project API standards and arithmetic testing standards before preparing the design."
                    )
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