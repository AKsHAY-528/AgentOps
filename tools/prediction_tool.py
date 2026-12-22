# ============================================================
# AGENTOPS - ML PREDICTION TOOLS
# ============================================================

import json

from functools import lru_cache

from ml.predict import (
    load_prediction_pipeline,
    load_pending_orders,
    generate_predictions,
    generate_risk_summary
)


# ============================================================
# 1. MODEL CACHING
# ============================================================

@lru_cache(maxsize=1)
def get_cached_model():

    return load_prediction_pipeline()


# ============================================================
# 2. GENERATE ML PREDICTIONS
# ============================================================

def get_predictions(city=None):

    # Load cached model
    model, config = get_cached_model()

    # Retrieve pending orders
    orders = load_pending_orders()

    # Apply optional city filter
    if city is not None:

        if not isinstance(city, str) or not city.strip():

            raise ValueError("Invalid city name.")

        orders = orders[
            orders["customer_city"]
            .str.strip()
            .str.lower()
            == city.strip().lower()
        ].copy()

    if orders.empty:
        return orders

    # Generate predictions
    predictions = generate_predictions(
        orders,
        model,
        config
    )

    return predictions


# ============================================================
# 3. OVERALL RISK SUMMARY
# ============================================================

def get_risk_summary():

    predictions = get_predictions()

    if predictions.empty:

        return {
            "message": "No pending orders available."
        }

    summary = generate_risk_summary(
        predictions
    )

    return summary


# ============================================================
# 4. HIGHEST-RISK ORDERS
# ============================================================

def get_top_risk_orders(limit=5, city=None):

    # Validate input
    if type(limit) is not int or not 1 <= limit <= 20:

        raise ValueError(
            "Limit must be between 1 and 20."
        )

    predictions = get_predictions(city)

    if predictions.empty:

        return {
            "message": "No matching pending orders found."
        }

    # Select relevant columns
    columns = [
        "order_id",
        "customer_city",
        "delivery_partner",
        "order_value",
        "weather_condition",
        "warehouse_load",
        "traffic_level",
        "distance_km",
        "risk_percentage",
        "risk_level",
        "recommended_action"
    ]

    # Sort and select top N orders
    top_orders = (
        predictions
        .sort_values(
            by="delay_risk_score",
            ascending=False
        )
        .head(limit)
    )

    return top_orders[columns].to_dict(
        orient="records"
    )


# ============================================================
# 5. INDIVIDUAL ORDER PREDICTION
# ============================================================

def get_order_prediction(order_id):

    if not isinstance(order_id, str) or not order_id.strip():

        raise ValueError("Invalid order ID.")

    orders = load_pending_orders()

    order = orders[
        orders["order_id"]
        == order_id.strip().upper()
    ].copy()

    if order.empty:

        return {
            "message": "Pending order not found.",
            "order_id": order_id
        }

    model, config = get_cached_model()

    prediction = generate_predictions(
        order,
        model,
        config
    )

    result = prediction.iloc[0]

    return {

        "order_id": str(result["order_id"]),

        "customer_city": str(result["customer_city"]),

        "delivery_partner":
            str(result["delivery_partner"]),

        "order_value":
            float(result["order_value"]),

        "distance_km":
            int(result["distance_km"]),

        "warehouse_load":
            int(result["warehouse_load"]),

        "weather_condition":
            str(result["weather_condition"]),

        "traffic_level":
            str(result["traffic_level"]),

        "delay_risk_score":
            round(float(result["delay_risk_score"]), 4),

        "risk_percentage":
            float(result["risk_percentage"]),

        "risk_level":
            str(result["risk_level"]),

        "predicted_delay":
            int(result["predicted_delay"]),

        "recommended_action":
            str(result["recommended_action"]),

        "model_version":
            str(result["model_version"])
    }


# ============================================================
# 6. CITY-SPECIFIC RISK SUMMARY
# ============================================================

def get_city_risk_summary(city):

    predictions = get_predictions(city)

    if predictions.empty:

        return {
            "message": "No pending orders found.",
            "city": city
        }

    summary = generate_risk_summary(
        predictions
    )

    summary["city"] = city

    return summary


# ============================================================
# 7. PREDICTION TOOL REGISTRY
# ============================================================

PREDICTION_TOOLS = {

    "get_risk_summary":
        get_risk_summary,

    "get_top_risk_orders":
        get_top_risk_orders,

    "get_order_prediction":
        get_order_prediction,

    "get_city_risk_summary":
        get_city_risk_summary
}


# ============================================================
# 8. TEST ALL PREDICTION TOOLS
# ============================================================

def main():

    print("=" * 65)
    print("AGENTOPS - ML PREDICTION TOOLS")
    print("=" * 65)

    # Test 1
    print("\nTEST 1 - OVERALL RISK SUMMARY")

    print(
        json.dumps(
            get_risk_summary(),
            indent=4
        )
    )

    # Test 2
    print("\nTEST 2 - TOP 3 HIGHEST-RISK ORDERS")

    print(
        json.dumps(
            get_top_risk_orders(limit=3),
            indent=4
        )
    )

    # Test 3
    print("\nTEST 3 - SINGLE ORDER PREDICTION")

    print(
        json.dumps(
            get_order_prediction("ORD09001"),
            indent=4
        )
    )

    # Test 4
    print("\nTEST 4 - BENGALURU RISK ANALYSIS")

    print(
        json.dumps(
            get_city_risk_summary("Bengaluru"),
            indent=4
        )
    )

    # Test 5
    print("\nTEST 5 - CITY FILTERING")

    print(
        json.dumps(
            get_top_risk_orders(
                limit=2,
                city="Bengaluru"
            ),
            indent=4
        )
    )

    # Test 6
    print("\nTEST 6 - INVALID ORDER HANDLING")

    print(
        json.dumps(
            get_order_prediction("ORD99999"),
            indent=4
        )
    )

    # Display cache performance
    print("\nMODEL CACHE INFORMATION")

    print(get_cached_model.cache_info())

    print("\nPrediction tool tests completed!")


if __name__ == "__main__":
    main()
    