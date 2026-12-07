import json

from dotenv import load_dotenv
from openai import OpenAI

from app.tool_registry import tool_definitions, tool_registry

# ============================================================
# STEP 1: Load environment variables
# ============================================================

load_dotenv()

# ============================================================
# STEP 2: Create the OpenAI client
# ============================================================

client = OpenAI()

# ============================================================
# STEP 5: Send the user's request to the LLM
# ============================================================

response = client.responses.create(
    model="gpt-5.6-luna",
    input="Give the size of the file sample.txt and then read its contents.",
    tools=tool_definitions
)


# ============================================================
# STEP 6: Agent loop
#
# Keep interacting with the LLM until it gives us
# a final text response.
# ============================================================

while True:

    # --------------------------------------------------------
    # STEP 7: Find all tool calls requested by the LLM
    # --------------------------------------------------------

    tool_calls = []

    for item in response.output:

        if item.type == "function_call":
            tool_calls.append(item)


    # --------------------------------------------------------
    # STEP 8: If there are no tool calls,
    # the LLM has finished and produced a final answer.
    # --------------------------------------------------------

    if not tool_calls:

        print(response.output_text)

        break


    # --------------------------------------------------------
    # STEP 9: Execute every tool requested by the LLM
    # --------------------------------------------------------

    tool_results = []

    for item in tool_calls:

        # Convert the JSON arguments from the LLM
        # into a Python dictionary.

        arguments = json.loads(item.arguments)

        # Find the actual Python function.

        selected_tool = tool_registry[item.name]

        result = selected_tool.execute(arguments)

        # If the result is not already a string,
        # convert it to JSON text.

        if not isinstance(result, str):
            result = json.dumps(result)

        # Store the tool result.

        tool_results.append(
            {
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": result
            }
        )


    # --------------------------------------------------------
    # STEP 10: Send the tool results back to the LLM
    #
    # The LLM can now:
    #
    # 1. Give us a final answer
    #
    # OR
    #
    # 2. Request more tools
    # --------------------------------------------------------

    response = client.responses.create(
    model="gpt-5.6-luna",
    previous_response_id=response.id,
    input=tool_results,
    tools=tool_definitions
    )