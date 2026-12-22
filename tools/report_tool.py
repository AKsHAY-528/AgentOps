# ============================================================
# AGENTOPS - AUTOMATED BUSINESS REPORT GENERATION
# ============================================================

import json

from datetime import datetime
from pathlib import Path

from tools.database_tool import DATABASE_TOOLS

from tools.prediction_tool import (
    get_risk_summary,
    get_top_risk_orders
)


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

REPORTS_DIR = BASE_DIR / "reports"

CHARTS_DIR = REPORTS_DIR / "charts"

PDF_DIR = REPORTS_DIR / "pdf"


# Create directories if they do not exist

REPORTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

CHARTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

PDF_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# 2. REPORT CONFIGURATION
# ============================================================

REPORT_TITLE = "AgentOps Business Operations Report"

COMPANY_NAME = "AgentOps"

REPORT_VERSION = "1.0.0"


# ============================================================
# 3. FETCH DATABASE INFORMATION
# ============================================================

def collect_database_data():

    database_data = {

        "overall_performance":
            DATABASE_TOOLS["get_overall_performance"](),

        "city_performance":
            DATABASE_TOOLS["get_city_performance"](),

        "partner_performance":
            DATABASE_TOOLS["get_partner_performance"](),

        "weather_performance":
            DATABASE_TOOLS["get_weather_performance"](),

        "delayed_order_value":
            DATABASE_TOOLS["get_delayed_order_value"](),

        "warehouse_performance":
            DATABASE_TOOLS["get_warehouse_performance"](),

        "pending_orders":
            DATABASE_TOOLS["get_pending_orders"]()
    }

    return database_data


# ============================================================
# 4. FETCH ML PREDICTIONS
# ============================================================

def collect_prediction_data():

    prediction_data = {

        "risk_summary": get_risk_summary(),

        "top_risk_orders": get_top_risk_orders(
            limit=10
        )
    }

    return prediction_data


# ============================================================
# 5. GENERATE REPORT METADATA
# ============================================================

def generate_report_metadata():

    current_time = datetime.now().astimezone()

    metadata = {

        "report_title": REPORT_TITLE,

        "company_name": COMPANY_NAME,

        "report_version": REPORT_VERSION,

        "generated_at": current_time.isoformat(
            timespec="seconds"
        ),

        "report_date": current_time.strftime(
            "%d %B %Y"
        ),

        "report_time": current_time.strftime(
            "%I:%M %p"
        ),

        "currency": "INR",

        "data_source": "Synthetic E-commerce Dataset"
    }

    return metadata


# ============================================================
# 6. VALIDATE REPORT DATA
# ============================================================

def validate_report_data(report_data):

    required_sections = [

        "metadata",

        "database",

        "predictions"
    ]

    for section in required_sections:

        if not report_data.get(section):

            raise ValueError(
                f"Missing report section: {section}"
            )

    database_data = report_data["database"]

    for name, records in database_data.items():

        if not isinstance(records, list) or not records:

            raise ValueError(
                f"Missing or invalid database data: {name}"
            )

    risk_summary = report_data["predictions"]["risk_summary"]

    required_risk_fields = [

        "total_pending_orders",

        "high_risk_orders",

        "medium_risk_orders",

        "low_risk_orders",

        "total_flagged_orders"
    ]

    for field in required_risk_fields:

        if field not in risk_summary:

            raise ValueError(
                f"Missing prediction field: {field}"
            )

    total_pending = risk_summary["total_pending_orders"]

    high_risk = risk_summary["high_risk_orders"]

    medium_risk = risk_summary["medium_risk_orders"]

    low_risk = risk_summary["low_risk_orders"]

    total_flagged = risk_summary["total_flagged_orders"]

    if high_risk + medium_risk + low_risk != total_pending:

        raise ValueError(
            "Risk category counts do not match pending orders."
        )

    if high_risk + medium_risk != total_flagged:

        raise ValueError(
            "Flagged order count is inconsistent."
        )

    top_orders = report_data["predictions"]["top_risk_orders"]

    if not isinstance(top_orders, list):

        raise ValueError(
            "Invalid top-risk order data."
        )

    return True


# ============================================================
# 7. COLLECT COMPLETE REPORT DATA
# ============================================================

def collect_report_data():

    report_data = {

        "metadata": generate_report_metadata(),

        "database": collect_database_data(),

        "predictions": collect_prediction_data()
    }

    validate_report_data(report_data)

    return report_data


# ============================================================
# 8. SAVE REPORT DATA AS JSON
# ============================================================

def save_report_data(report_data):

    output_path = REPORTS_DIR / "report_data.json"

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report_data,
            file,
            indent=4,
            default=str,
            ensure_ascii=False,
            allow_nan=False
        )

    return output_path


# ============================================================
# 9. DISPLAY REPORT SUMMARY
# ============================================================

def display_report_summary(report_data):

    metadata = report_data["metadata"]

    database = report_data["database"]

    predictions = report_data["predictions"]

    overall = database["overall_performance"][0]

    risk = predictions["risk_summary"]

    print("\n" + "=" * 65)

    print("REPORT METADATA")

    print("=" * 65)

    for key, value in metadata.items():

        print(f"{key}: {value}")

    print("\n" + "=" * 65)

    print("HISTORICAL DELIVERY PERFORMANCE")

    print("=" * 65)

    print(
        "Total Delivered Orders:",
        overall["total_delivered"]
    )

    print(
        "Delayed Orders:",
        overall["delayed_orders"]
    )

    print(
        "Delay Percentage:",
        f"{overall['delay_percentage']}%"
    )

    print("\n" + "=" * 65)

    print("ML PREDICTION SUMMARY")

    print("=" * 65)

    print(
        "Pending Orders:",
        risk["total_pending_orders"]
    )

    print(
        "High Risk Orders:",
        risk["high_risk_orders"]
    )

    print(
        "Medium Risk Orders:",
        risk["medium_risk_orders"]
    )

    print(
        "Low Risk Orders:",
        risk["low_risk_orders"]
    )

    print(
        "Flagged Orders:",
        risk["total_flagged_orders"]
    )

    print("\n" + "=" * 65)

    print("DATA COLLECTION SUMMARY")

    print("=" * 65)

    print(
        "Cities:",
        len(database["city_performance"])
    )

    print(
        "Delivery Partners:",
        len(database["partner_performance"])
    )

    print(
        "Weather Conditions:",
        len(database["weather_performance"])
    )

    print(
        "Warehouse Categories:",
        len(database["warehouse_performance"])
    )

    print(
        "Top Risk Orders:",
        len(predictions["top_risk_orders"])
    )


# ============================================================
# 10. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 65)

    print("AGENTOPS - REPORT DATA COLLECTION")

    print("=" * 65)

    print("\nCollecting business data...")

    report_data = collect_report_data()

    print("Data validation successful!")

    display_report_summary(report_data)

    output_path = save_report_data(
        report_data
    )

    print("\nReport data saved at:")

    print(output_path)

    print("\nReport data collection completed successfully!")


# ============================================================
# 11. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()