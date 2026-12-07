from pathlib import Path
from mcp.server import MCPServer
import sys
from app.knowledge_manager import (
    retrieve_knowledge,
    format_knowledge
)


mcp = MCPServer("ProjectKnowledgeServer")

KNOWLEDGE_DIR = Path("knowledge_base")


@mcp.resource("project://standards/coding")
def get_coding_standards() -> str:
    """Return the project coding standards."""

    file_path = KNOWLEDGE_DIR / "coding_standards.txt"

    return file_path.read_text(encoding="utf-8")


@mcp.prompt()
def review_python_code(code: str) -> str:
    """Generate a reusable Python code review prompt."""

    return (
        "Review the following Python code.\n\n"
        "Check correctness, readability, security, "
        "and error handling.\n\n"
        f"Code:\n{code}"
    )

@mcp.resource("project://standards/testing")
def get_testing_standards() -> str:
    """Return the project testing standards."""

    file_path = KNOWLEDGE_DIR / "testing_standards.txt"

    return file_path.read_text(encoding="utf-8")


@mcp.tool()
def search_project_knowledge(query: str) -> str:

    """Search internal software engineering standards
    for relevant project knowledge."""

    modified_query = query.strip()

    if not modified_query:
        return "No query provided."

    if len(modified_query) > 500:
        return "Query is too long. Please provide a shorter query."

    retrieved_documents = retrieve_knowledge(
        modified_query
    )

    if not retrieved_documents:
        return "No relevant project knowledge found."

    return format_knowledge(retrieved_documents)


if __name__ == "__main__":

    if "--http" in sys.argv:

        mcp.run(
            transport="streamable-http",
            host="127.0.0.1",
            port=8000
        )

    else:

        mcp.run(transport="stdio")