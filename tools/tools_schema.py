# ============================================================
# AGENTOPS - LLM TOOL DEFINITIONS
# ============================================================

TOOL_DESCRIPTIONS = {

    "get_overall_performance":
        "Get total delivered orders, delayed orders "
        "and overall delivery delay percentage.",

    "get_city_performance":
        "Get city-wise delivery performance, "
        "delayed order counts and delay percentages. "
        "Use for city comparisons and rankings.",

    "get_partner_performance":
        "Get delivery partner and courier performance. "
        "Use to identify the best or worst courier "
        "based on historical delay percentages.",

    "get_weather_performance":
        "Analyze delivery delays associated with "
        "weather conditions such as rain and storms.",

    "get_delayed_order_value":
        "Get the total and average monetary value "
        "of historically delayed orders in INR. "
        "This represents order value, not financial loss.",

    "get_warehouse_performance":
        "Analyze delivery delays across low, medium "
        "and high warehouse utilization categories.",

    "get_pending_orders":
        "Get the number of pending orders, their "
        "total value and average order value in INR."
}


# Convert descriptions into Gemini tool definitions

def get_tool_schemas():

    tools = []

    for name, description in TOOL_DESCRIPTIONS.items():

        tool = {

            "type": "function",

            "name": name,

            "description": description,

            "parameters": {

                "type": "object",

                "properties": {}
            }
        }

        tools.append(tool)

    return tools


if __name__ == "__main__":

    import json

    print(
        json.dumps(
            get_tool_schemas(),
            indent=4
        )
    )