from typing_extensions import TypedDict

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph import START, END, StateGraph

from app.langchain_tools import (
    read_file,
    list_files,
    get_file_size
)


load_dotenv()


model = ChatOpenAI(
    model="gpt-5.6-luna",
    use_responses_api=True
)


agent = create_agent(
    model=model,
    tools=[
        read_file,
        list_files,
        get_file_size
    ],
    system_prompt=(
        "You are a careful software engineering assistant. "
        "Use tools when needed and do not guess file information."
    )
)


class State(TypedDict):
    user_request: str
    agent_response: str


def assistant_node(state: State):

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": state["user_request"]
                }
            ]
        }
    )

    return {
        "agent_response": result["messages"][-1].text
    }


graph_builder = StateGraph(State)

graph_builder.add_node(
    "assistant_node",
    assistant_node
)

graph_builder.add_edge(
    START,
    "assistant_node"
)

graph_builder.add_edge(
    "assistant_node",
    END
)


graph = graph_builder.compile()


result = graph.invoke(
    {
        "user_request": "Read sample.txt and tell me what it contains.",
        "agent_response": ""
    }
)


print(result["agent_response"])