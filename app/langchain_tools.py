from langchain.tools import tool

from app import tools


@tool
def read_file(file_path: str) -> str:

    """Read the contents of a text file."""

    return tools.read_file(file_path)


@tool
def list_files(directory_path: str) -> list[str]:

    """List files and folders inside a directory."""

    return tools.list_files(directory_path)


@tool
def get_file_size(file_path: str) -> int:

    """Get the size of a file in bytes."""

    return tools.get_file_size(file_path)


@tool
def run_python_tests(
    code: str,
    test_code: str,
    python_executable: str | None = None
) -> dict:

    """Execute Python assertions inside a restricted Docker sandbox."""

    return tools.run_python_tests(
        code,
        test_code,
        python_executable
    )


@tool
def run_project_tests(
    test_framework: str,
    python_executable: str | None = None
) -> dict:

    """Run project tests inside a restricted Docker sandbox."""

    return tools.run_project_tests(
        test_framework,
        python_executable
    )