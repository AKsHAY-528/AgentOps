# ============================================================
# AGENTOPS - DATABASE TOOLS
# ============================================================

import json

from database.queries import (
    execute_query,
    overall_performance,
    city_performance,
    partner_performance,
    weather_performance,
    delayed_order_value,
    warehouse_performance
)


# 1. Overall delivery performance

def get_overall_performance():

    df = overall_performance()

    return df.to_dict(orient="records")


# 2. City-wise delivery performance

def get_city_performance():

    df = city_performance()

    return df.to_dict(orient="records")


# 3. Delivery partner performance

def get_partner_performance():

    df = partner_performance()

    return df.to_dict(orient="records")


# 4. Weather performance

def get_weather_performance():

    df = weather_performance()

    return df.to_dict(orient="records")


# 5. Delayed order financial exposure

def get_delayed_order_value():

    df = delayed_order_value()

    return df.to_dict(orient="records")


# 6. Warehouse performance

def get_warehouse_performance():

    df = warehouse_performance()

    return df.to_dict(orient="records")


# 7. Pending order count

def get_pending_orders():

    query = """
        SELECT
            COUNT(*) AS pending_orders,
            SUM(order_value) AS total_order_value,
            ROUND(AVG(order_value), 2)
                AS average_order_value
        FROM orders
        WHERE order_status = 'Pending'
    """

    df = execute_query(query)

    return df.to_dict(orient="records")


# ============================================================
# TOOL REGISTRY
# ============================================================

DATABASE_TOOLS = {

    "get_overall_performance":
        get_overall_performance,

    "get_city_performance":
        get_city_performance,

    "get_partner_performance":
        get_partner_performance,

    "get_weather_performance":
        get_weather_performance,

    "get_delayed_order_value":
        get_delayed_order_value,

    "get_warehouse_performance":
        get_warehouse_performance,

    "get_pending_orders":
        get_pending_orders
}


# ============================================================
# TEST DATABASE TOOLS
# ============================================================

if __name__ == "__main__":

    for name, function in DATABASE_TOOLS.items():

        print("\n" + "=" * 60)

        print("Testing:", name)

        print("=" * 60)

        result = function()

        print(
            json.dumps(
                result,
                indent=4,
                default=str
            )
        )