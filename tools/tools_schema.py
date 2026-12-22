import json


# ============================================================
# 1. DATABASE TOOL DESCRIPTIONS
# ============================================================

DATABASE_TOOL_DESCRIPTIONS = {

    "get_overall_performance":
        "Get historical delivery performance, total delivered "
        "orders, delayed orders and delay percentage.",

    "get_city_performance":
        "Compare historical delivery performance across cities.",

    "get_partner_performance":
        "Compare historical delivery performance across "
        "delivery partners.",

    "get_weather_performance":
        "Analyze historical delivery delays across different "
        "weather conditions.",

    "get_delayed_order_value":
        "Get total and average order value of historically "
        "delayed orders in INR.",

    "get_warehouse_performance":
        "Analyze historical delivery delays across different "
        "warehouse utilization categories.",

    "get_pending_orders":
        "Get the number of pending orders, their total value "
        "and average order value in INR."
}


# ============================================================
# 2. ML PREDICTION TOOL DESCRIPTIONS
# ============================================================

PREDICTION_TOOL_DESCRIPTIONS = {

    "get_risk_summary":
        "Get the machine learning prediction summary for all "
        "pending orders, including high, medium and low risk "
        "counts, flagged orders and their monetary value.",

    "get_top_risk_orders":
        "Retrieve pending orders with the highest predicted "
        "delivery delay risk. Optionally filter by city.",

    "get_order_prediction":
        "Get the predicted delivery delay risk, risk level "
        "and recommended action for a specific pending order.",

    "get_city_risk_summary":
        "Get the machine learning risk summary for pending "
        "orders in a specific city."
}


# ============================================================
# 3. TOOL PARAMETER DEFINITIONS
# ============================================================

TOOL_PARAMETERS = {

    "get_top_risk_orders": {

        "type": "object",

        "properties": {

            "limit": {
                "type": "integer",
                "description":
                    "Number of orders to retrieve. "
                    "Default is 5. Allowed range is 1 to 20."
            },

            "city": {
                "type": "string",
                "description":
                    "Optional customer city such as Bengaluru, "
                    "Mumbai, Delhi or Pune."
            }
        }
    },

    "get_order_prediction": {

        "type": "object",

        "properties": {

            "order_id": {
                "type": "string",
                "description":
                    "Unique pending order ID, for example "
                    "ORD09597."
            }
        },

        "required": ["order_id"]
    },

    "get_city_risk_summary": {

        "type": "object",

        "properties": {

            "city": {
                "type": "string",
                "description":
                    "Customer city for which predicted "
                    "delivery risk should be analyzed."
            }
        },

        "required": ["city"]
    }
}


# ============================================================
# 4. GENERATE TOOL SCHEMAS
# ============================================================

def get_tool_schemas():

    all_descriptions = {
        **DATABASE_TOOL_DESCRIPTIONS,
        **PREDICTION_TOOL_DESCRIPTIONS
    }

    schemas = []

    for name, description in all_descriptions.items():

        parameters = TOOL_PARAMETERS.get(
            name,
            {
                "type": "object",
                "properties": {}
            }
        )

        schema = {

            "type": "function",

            "name": name,

            "description": description,

            "parameters": parameters
        }

        schemas.append(schema)

    return schemas


# ============================================================
# 5. TEST TOOL SCHEMAS
# ============================================================

def main():

    schemas = get_tool_schemas()

    print("=" * 60)
    print("AGENTOPS - TOOL SCHEMA REGISTRY")
    print("=" * 60)

    print(
        "\nDatabase tools:",
        len(DATABASE_TOOL_DESCRIPTIONS)
    )

    print(
        "Prediction tools:",
        len(PREDICTION_TOOL_DESCRIPTIONS)
    )

    print("Total tools:", len(schemas))

    print("\nREGISTERED TOOLS")

    for index, schema in enumerate(schemas, start=1):

        print(f"{index}. {schema['name']}")

    print("\nML PREDICTION TOOL SCHEMAS")

    for schema in schemas:

        if schema["name"] in PREDICTION_TOOL_DESCRIPTIONS:

            print(
                json.dumps(
                    schema,
                    indent=4
                )
            )

    print("\nTool schemas generated successfully!")


if __name__ == "__main__":
    main()