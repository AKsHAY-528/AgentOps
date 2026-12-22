# ============================================================
# AGENTOPS - DATABASE TOOL CALLING AGENT
# ============================================================

import json

from agents.llm import create_client

from app.config import GEMINI_MODEL

from tools.database_tool import DATABASE_TOOLS

from tools.tools_schema import get_tool_schemas


# ============================================================
# 1. SYSTEM INSTRUCTIONS
# ============================================================

SYSTEM_INSTRUCTIONS = """
You are AgentOps, an AI business operations assistant.

You analyze a synthetic e-commerce order database.

Rules:

1. Use available tools for factual business questions.

2. Never invent numerical results.

3. Use only the information returned by tools
   when discussing operational statistics.

4. If information is unavailable, explain that clearly.

5. Monetary values are in Indian Rupees.

6. Delayed order value is not financial loss.

7. Historical delays and future predictions
   are different concepts.

8. Keep responses concise and professional.

9. Include relevant percentages and counts.

10. Do not claim that an action was performed
    unless a tool actually performed it.

11. Use only the provided tools.

12. Never request or reveal credentials.
"""


# ============================================================
# 2. EXECUTE SELECTED TOOL
# ============================================================

def execute_tool(tool_name, arguments=None):

    if tool_name not in DATABASE_TOOLS:

        raise ValueError(
            f"Unknown tool requested: {tool_name}"
        )

    if arguments:

        raise ValueError(
            "This tool does not accept arguments."
        )

    print(f"\n[TOOL SELECTED] {tool_name}")

    function = DATABASE_TOOLS[tool_name]

    result = function()

    print("[TOOL EXECUTED SUCCESSFULLY]")

    return result


# ============================================================
# 3. AI AGENT WORKFLOW
# ============================================================

def run_agent(user_question):

    client = create_client()

    tools = get_tool_schemas()

    max_steps = 5

    try:

        # Send user question to Gemini

        interaction = client.interactions.create(

            model=GEMINI_MODEL,

            input=user_question,

            system_instruction=SYSTEM_INSTRUCTIONS,

            tools=tools
        )

        # Process tool calls

        for _ in range(max_steps):

            function_calls = [

                step

                for step in interaction.steps

                if step.type == "function_call"
            ]

            # Return final response when no tools are requested

            if not function_calls:

                return (
                    interaction.output_text
                    or "No response was generated."
                )

            tool_results = []

            # Execute requested tools

            for call in function_calls:

                tool_name = call.name

                arguments = call.arguments or {}

                result = execute_tool(
                    tool_name,
                    arguments
                )

                # Prepare tool result for Gemini

                tool_results.append({

                    "type": "function_result",

                    "name": tool_name,

                    "call_id": call.id,

                    "result": [

                        {
                            "type": "text",

                            "text": json.dumps(
                                result,
                                default=str
                            )
                        }
                    ]
                })

            # Return database results to Gemini

            interaction = client.interactions.create(

                model=GEMINI_MODEL,

                previous_interaction_id=interaction.id,

                input=tool_results,

                system_instruction=SYSTEM_INSTRUCTIONS,

                tools=tools
            )

        if not any(
            step.type == "function_call"
            for step in interaction.steps
        ):

            return interaction.output_text

        return (
            "Maximum tool execution limit reached."
        )

    finally:

        client.close()


# ============================================================
# 4. INTERACTIVE TERMINAL CHAT
# ============================================================

def main():

    print("=" * 65)

    print("AGENTOPS - AI DATABASE ASSISTANT")

    print("=" * 65)

    print("\nAsk questions about business operations.")

    print("Type 'exit' to stop the assistant.")

    while True:

        user_question = input("\nYou: ").strip()

        if user_question.lower() in [
            "exit",
            "quit"
        ]:

            print("\nAgentOps session closed.")

            break

        if not user_question:

            continue

        try:

            response = run_agent(user_question)

            print("\nAgentOps:")

            print(response)

        except Exception as error:

            print("\nUnable to complete request.")

            print("Error Type:", type(error).__name__)

            print(
                "Status Code:",
                getattr(error, "code", "Unavailable")
            )

            if isinstance(error, ValueError):

                print(
                    "Details:",
                    str(error)[:300]
                )


if __name__ == "__main__":
    main()