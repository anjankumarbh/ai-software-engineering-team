from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from app.langchain_tools import (
    read_file,
    list_files,
    get_file_size
)
from app.schemas import DirectoryReport, FileReport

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
        "Use the available tools when you need file-system information. "
        "Do not guess file contents or file sizes. "
        "Keep the final answer clear and concise."
    ),
    response_format=DirectoryReport
)



result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": 
                    "Inspect the current directory and return all files/folders and the total count."
            }
        ]
    }
)

# for message in result["messages"]:
#     print(type(message).__name__)
#     print(message)
#     print("-----")

print(result["structured_response"])