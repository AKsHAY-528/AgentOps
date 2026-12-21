# ============================================================
# AGENTOPS - MACHINE LEARNING PREDICTION PIPELINE
# ============================================================

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sqlalchemy import text

from database.connection import engine


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODELS_DIR = BASE_DIR / "models"

REPORTS_DIR = BASE_DIR / "reports"

MODEL_PATH = MODELS_DIR / "delay_model.joblib"

CONFIG_PATH = MODELS_DIR / "model_config.json"

HIGH_RISK_THRESHOLD = 0.60


# ============================================================
# 2. LOAD TRAINED MODEL AND CONFIGURATION
# ============================================================

def load_prediction_pipeline():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}"
        )

    if not CONFIG_PATH.exists():

        raise FileNotFoundError(
            f"Configuration file not found: {CONFIG_PATH}"
        )

    # Load trained model

    model = joblib.load(MODEL_PATH)

    # Load model configuration

    with open(
        CONFIG_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        config = json.load(file)

    # Validate saved configuration

    threshold = float(config["threshold"])

    if not 0 < threshold < HIGH_RISK_THRESHOLD:

        raise ValueError(
            "Invalid classification threshold."
        )

    if list(model.feature_names_in_) != config["features"]:

        raise ValueError(
            "Model features and configuration do not match."
        )

    return model, config


# ============================================================
# 3. RETRIEVE PENDING ORDERS
# ============================================================

def load_pending_orders():

    query = """
        SELECT *
        FROM orders
        WHERE order_status = 'Pending'
        ORDER BY order_id
    """

    with engine.connect() as connection:

        df = pd.read_sql(
            text(query),
            connection,
            parse_dates=["order_date"]
        )

    return df


# ============================================================
# 4. VALIDATE INPUT FEATURES
# ============================================================

def validate_features(df, features):

    missing_columns = [

        feature
        for feature in features
        if feature not in df.columns

    ]

    if missing_columns:

        raise ValueError(
            f"Missing input features: {missing_columns}"
        )

    if df[features].isnull().any().any():

        raise ValueError(
            "Missing values detected in prediction input."
        )

    if not df["warehouse_load"].between(0, 100).all():

        raise ValueError(
            "Warehouse load must be between 0 and 100."
        )

    if (df["distance_km"] <= 0).any():

        raise ValueError(
            "Delivery distance must be positive."
        )

    if (df["order_value"] <= 0).any():

        raise ValueError(
            "Order value must be positive."
        )


# ============================================================
# 5. GENERATE PREDICTIONS
# ============================================================

def generate_predictions(df, model, config):

    # Create independent copy

    predictions = df.copy()

    # Retrieve configuration

    features = config["features"]

    threshold = float(config["threshold"])

    # Validate input

    validate_features(predictions, features)

    # Select approved features

    X = predictions[features]

    # Calculate delay probabilities

    probabilities = model.predict_proba(X)[:, 1]

    # Store risk scores

    predictions["delay_risk_score"] = probabilities

    # Apply optimized classification threshold

    predictions["predicted_delay"] = (
        probabilities >= threshold
    ).astype(int)

    # Convert scores into percentages for display

    predictions["risk_percentage"] = (
        probabilities * 100
    ).round(2)

    # Assign risk categories

    predictions["risk_level"] = np.select(

        [
            probabilities >= HIGH_RISK_THRESHOLD,

            probabilities >= threshold
        ],

        [
            "High",
            "Medium"
        ],

        default="Low"
    )

    # Generate recommended actions

    recommendations = {

        "High": "Prioritize manual review",

        "Medium": "Monitor delivery",

        "Low": "Normal processing"
    }

    predictions["recommended_action"] = (

        predictions["risk_level"].map(
            recommendations
        )
    )

    # Store model version

    predictions["model_version"] = (
        config["model_version"]
    )

    # Sort orders by descending risk

    predictions = predictions.sort_values(

        by="delay_risk_score",

        ascending=False

    ).reset_index(drop=True)

    return predictions


# ============================================================
# 6. GENERATE BUSINESS SUMMARY
# ============================================================

def generate_risk_summary(predictions):

    total_orders = len(predictions)

    high_risk = predictions[
        predictions["risk_level"] == "High"
    ]

    medium_risk = predictions[
        predictions["risk_level"] == "Medium"
    ]

    low_risk = predictions[
        predictions["risk_level"] == "Low"
    ]

    flagged_orders = predictions[
        predictions["predicted_delay"] == 1
    ]

    summary = {

        "total_pending_orders":
            int(total_orders),

        "high_risk_orders":
            int(len(high_risk)),

        "medium_risk_orders":
            int(len(medium_risk)),

        "low_risk_orders":
            int(len(low_risk)),

        "total_flagged_orders":
            int(len(flagged_orders)),

        "flagged_order_percentage":
            round(
                len(flagged_orders) /
                total_orders * 100,
                2
            ),

        "average_risk_percentage":
            round(
                float(
                    predictions[
                        "delay_risk_score"
                    ].mean()
                ) * 100,
                2
            ),

        "flagged_order_value":
            round(
                float(
                    flagged_orders[
                        "order_value"
                    ].sum()
                ),
                2
            ),

        "high_risk_order_value":
            round(
                float(
                    high_risk[
                        "order_value"
                    ].sum()
                ),
                2
            )
    }

    return summary


# ============================================================
# 7. PREDICT A SINGLE ORDER
# ============================================================

def predict_single_order(order):

    model, config = load_prediction_pipeline()

    # Convert dictionary into DataFrame

    order_df = pd.DataFrame([order])

    # Generate prediction

    prediction = generate_predictions(
        order_df,
        model,
        config
    )

    result = prediction.iloc[0]

    return {

        "order_id":
            str(result["order_id"]),

        "delay_risk_score":
            round(
                float(result["delay_risk_score"]),
                4
            ),

        "risk_percentage":
            float(result["risk_percentage"]),

        "predicted_delay":
            int(result["predicted_delay"]),

        "risk_level":
            str(result["risk_level"]),

        "recommended_action":
            str(result["recommended_action"]),

        "model_version":
            str(result["model_version"])
    }


# ============================================================
# 8. SAVE PREDICTION REPORT
# ============================================================

def save_predictions(predictions, summary):

    REPORTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    prediction_path = (
        REPORTS_DIR / "pending_order_predictions.csv"
    )

    summary_path = (
        REPORTS_DIR / "prediction_summary.json"
    )

    # Select useful report columns

    report_columns = [

        "order_id",

        "order_date",

        "customer_city",

        "product_category",

        "order_value",

        "delivery_partner",

        "distance_km",

        "warehouse_load",

        "weather_condition",

        "traffic_level",

        "promised_delivery_days",

        "delay_risk_score",

        "risk_percentage",

        "predicted_delay",

        "risk_level",

        "recommended_action",

        "model_version"
    ]

    # Save predictions

    predictions[report_columns].to_csv(

        prediction_path,

        index=False
    )

    # Save business summary

    with open(
        summary_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4
        )

    print("\nPrediction report saved at:")

    print(prediction_path)

    print("\nPrediction summary saved at:")

    print(summary_path)


# ============================================================
# 9. MAIN PREDICTION WORKFLOW
# ============================================================

def main():

    print("=" * 70)

    print("AGENTOPS - DELIVERY RISK PREDICTION")

    print("=" * 70)

    # Load model and configuration

    model, config = load_prediction_pipeline()

    print("\nModel loaded successfully!")

    print("Model:", config["model_name"])

    print("Version:", config["model_version"])

    print("Threshold:", config["threshold"])

    # Retrieve pending orders

    pending_orders = load_pending_orders()

    print(
        "\nTotal Pending Orders:",
        len(pending_orders)
    )

    if pending_orders.empty:

        print("No pending orders available.")

        return

    # Generate batch predictions

    predictions = generate_predictions(

        pending_orders,

        model,

        config
    )

    # Validate prediction outputs

    assert len(predictions) == len(pending_orders)

    assert predictions["order_id"].is_unique

    assert predictions[
        "delay_risk_score"
    ].between(0, 1).all()

    assert predictions[
        "risk_level"
    ].isin(["Low", "Medium", "High"]).all()

    # Generate summary

    summary = generate_risk_summary(
        predictions
    )

    # Display business summary

    print("\n" + "=" * 70)

    print("DELIVERY RISK SUMMARY")

    print("=" * 70)

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        if "value" in key:

            print(
                f"{label}: INR {value:,.2f}"
            )

        elif "percentage" in key:

            print(
                f"{label}: {value:.2f}%"
            )

        else:

            print(
                f"{label}: {value}"
            )

    # Display top 10 highest-risk orders

    print("\n" + "=" * 70)

    print("TOP 10 HIGHEST-RISK ORDERS")

    print("=" * 70)

    display_columns = [

        "order_id",

        "customer_city",

        "delivery_partner",

        "order_value",

        "risk_percentage",

        "risk_level",

        "recommended_action"
    ]

    print(

        predictions[display_columns]

        .head(10)

        .to_string(index=False)
    )

    # Delivery partner risk analysis

    print("\n" + "=" * 70)

    print("DELIVERY PARTNER RISK ANALYSIS")

    print("=" * 70)

    partner_summary = (

        predictions.groupby("delivery_partner")

        .agg(

            total_orders=("order_id", "count"),

            flagged_orders=("predicted_delay", "sum"),

            average_risk=("risk_percentage", "mean")
        )

        .sort_values(
            by="average_risk",
            ascending=False
        )
    )

    print(
        partner_summary.round(2).to_string()
    )

    # Save reports

    save_predictions(
        predictions,
        summary
    )

    # --------------------------------------------------------
    # Test single-order prediction
    # --------------------------------------------------------

    print("\n" + "=" * 70)

    print("SINGLE ORDER PREDICTION TEST")

    print("=" * 70)

    sample_order = {

        "order_id": "TEST001",

        "customer_city": "Bengaluru",

        "product_category": "Electronics",

        "order_value": 45000,

        "payment_method": "COD",

        "delivery_partner": "Courier_D",

        "distance_km": 1800,

        "warehouse_load": 95,

        "weather_condition": "Storm",

        "traffic_level": "High"
    }

    result = predict_single_order(
        sample_order
    )

    print(
        json.dumps(
            result,
            indent=4
        )
    )

    print("\nPrediction pipeline completed successfully!")


# ============================================================
# 10. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()