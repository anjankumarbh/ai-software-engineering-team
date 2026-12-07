from app.tool import Tool
from app import tools
from app.schemas import FileInput
from app.schemas import DirectoryInput

read_file_tool = Tool(
    name="read_file",
    description="Read the contents of a text file.",
    function=tools.read_file,
    input_model=FileInput
)

list_files_tool = Tool(
    name="list_files",
    description="List the files and folders inside a directory.",
    function=tools.list_files,
    input_model=DirectoryInput
)

get_file_size_tool = Tool(
    name="get_file_size",
    description="Get the size of a file in bytes.",
    function=tools.get_file_size,
    input_model=FileInput
)

registered_tools = [
    read_file_tool,
    list_files_tool,
    get_file_size_tool
]

tool_definitions = []
tool_registry = {}

for tool in registered_tools:
    tool_definitions.append(
        tool.get_definition()
    )

    tool_registry[tool.name] = tool

