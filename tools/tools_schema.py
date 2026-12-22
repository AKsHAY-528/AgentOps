"""AgentOps tool descriptions and Gemini function schemas."""

import json
from copy import deepcopy


DATABASE_TOOL_DESCRIPTIONS = {
    "get_overall_performance": "Historical delivered count, delayed count and delay percentage.",
    "get_city_performance": "Compare historical delay counts and rates by city.",
    "get_partner_performance": "Compare historical delays by delivery partner.",
    "get_weather_performance": "Compare historical delays by weather condition.",
    "get_delayed_order_value": "Total and average historical delayed order value in INR.",
    "get_warehouse_performance": "Historical delays by warehouse load category.",
    "get_pending_orders": "Pending order count, total value and average value in INR.",
}

PREDICTION_TOOL_DESCRIPTIONS = {
    "get_risk_summary": "ML risk categories, flagged counts and values for all pending orders.",
    "get_top_risk_orders": "Rank pending orders by predicted delay risk, optionally by city.",
    "get_order_prediction": "Get a pending order's predicted risk and recommended action.",
    "get_city_risk_summary": "Get ML risk categories for pending orders in one city.",
}

REPORT_TOOL_DESCRIPTIONS = {
    "generate_pdf_report": (
        "Create and save one complete local business operations PDF for the current "
        "dataset. Includes historical performance, charts, ML risks, priority orders "
        "and recommendations. Only call for explicit requests to create a full report. "
        "No filters, date ranges, custom reports, email or uploads. Do not call for "
        "questions about reports or requests for a text summary."
    )
}

EMAIL_TOOL_DESCRIPTIONS = {
    "preview_report_email": (
        "Prepare a local dry-run email with the full current AgentOps report attached. "
        "Use only for an explicit request to draft or preview a report email. "
        "The terminal asks for one recipient and approval. No email is sent."
    )
}

CITY = {"type": "string", "description": "Customer city, for example Bengaluru."}

TOOL_PARAMETERS = {
    "get_top_risk_orders": {
        "type": "object",
        "properties": {
            "limit": {"type": "integer", "description": "1 to 20 orders. Default 5."},
            "city": CITY,
        },
    },
    "get_order_prediction": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "Pending order ID such as ORD09597."}
        },
        "required": ["order_id"],
    },
    "get_city_risk_summary": {
        "type": "object",
        "properties": {"city": CITY},
        "required": ["city"],
    },
}


def get_tool_schemas():
    descriptions = {
        **DATABASE_TOOL_DESCRIPTIONS,
        **PREDICTION_TOOL_DESCRIPTIONS,
        **REPORT_TOOL_DESCRIPTIONS,
        **EMAIL_TOOL_DESCRIPTIONS,
    }
    return [
        {
            "type": "function",
            "name": name,
            "description": description,
            "parameters": deepcopy(TOOL_PARAMETERS.get(name, {"type": "object", "properties": {}})),
        }
        for name, description in descriptions.items()
    ]


def main():
    schemas = get_tool_schemas()
    print("AGENTOPS - TOOL SCHEMA REGISTRY")
    print("Database tools:", len(DATABASE_TOOL_DESCRIPTIONS))
    print("Prediction tools:", len(PREDICTION_TOOL_DESCRIPTIONS))
    print("Report tools:", len(REPORT_TOOL_DESCRIPTIONS))
    print("Email tools:", len(EMAIL_TOOL_DESCRIPTIONS))
    print("Total tools:", len(schemas))
    for number, schema in enumerate(schemas, 1):
        print(f"{number}. {schema['name']}")
    print(json.dumps(schemas[-1], indent=4))


if __name__ == "__main__":
    main()
