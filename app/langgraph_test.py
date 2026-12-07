from typing_extensions import TypedDict

from langgraph.graph import START, END, StateGraph


class State(TypedDict):
    attempt: int
    tests_passed: bool
    result: str


def developer_node(state: State):
    new_attempt = state["attempt"] + 1

    return {
        "attempt": new_attempt,
        "result": f"Developer attempt {new_attempt}"
    }


def tester_node(state: State):

    if state["attempt"] >= 3:
        return {
            "tests_passed": True
        }

    return {
        "tests_passed": False
    }


def route_after_test(state: State):

    if state["tests_passed"]:
        return END

    return "developer_node"


graph_builder = StateGraph(State)

graph_builder.add_node(
    "developer_node",
    developer_node
)

graph_builder.add_node(
    "tester_node",
    tester_node
)


graph_builder.add_edge(
    START,
    "developer_node"
)

graph_builder.add_edge(
    "developer_node",
    "tester_node"
)

graph_builder.add_conditional_edges(
    "tester_node",
    route_after_test
)


graph = graph_builder.compile()


result = graph.invoke(
    {
        "attempt": 0,
        "tests_passed": False,
        "result": ""
    }
)


print(result)