import pandas as pd

from sqlalchemy import text

from database.connection import engine


# Execute SQL queries
def execute_query(query, params=None):

    with engine.connect() as connection:

        result = pd.read_sql(
            text(query),
            connection,
            params=params
        )

    return result


# 1. Overall delivery performance
def overall_performance():

    query = """
        SELECT
            COUNT(*) AS total_delivered,
            SUM(is_delayed) AS delayed_orders,
            ROUND(AVG(is_delayed) * 100, 2)
                AS delay_percentage
        FROM orders
        WHERE order_status = 'Delivered'
    """

    return execute_query(query)


# 2. City-wise delivery performance
def city_performance():

    query = """
        SELECT
            customer_city,
            COUNT(*) AS total_orders,
            SUM(is_delayed) AS delayed_orders,
            ROUND(AVG(is_delayed) * 100, 2)
                AS delay_percentage
        FROM orders
        WHERE order_status = 'Delivered'
        GROUP BY customer_city
        ORDER BY delay_percentage DESC
    """

    return execute_query(query)


# 3. Delivery partner performance
def partner_performance():

    query = """
        SELECT
            delivery_partner,
            COUNT(*) AS total_orders,
            SUM(is_delayed) AS delayed_orders,
            ROUND(AVG(is_delayed) * 100, 2)
                AS delay_percentage
        FROM orders
        WHERE order_status = 'Delivered'
        GROUP BY delivery_partner
        ORDER BY delay_percentage DESC
    """

    return execute_query(query)


# 4. Weather impact
def weather_performance():

    query = """
        SELECT
            weather_condition,
            COUNT(*) AS total_orders,
            SUM(is_delayed) AS delayed_orders,
            ROUND(AVG(is_delayed) * 100, 2)
                AS delay_percentage
        FROM orders
        WHERE order_status = 'Delivered'
        GROUP BY weather_condition
        ORDER BY delay_percentage DESC
    """

    return execute_query(query)


# 5. Order value associated with delays
def delayed_order_value():

    query = """
        SELECT
            COUNT(*) AS delayed_orders,
            SUM(order_value) AS total_order_value,
            ROUND(AVG(order_value), 2)
                AS average_order_value
        FROM orders
        WHERE is_delayed = 1
    """

    return execute_query(query)


# 6. Warehouse utilization analysis
def warehouse_performance():

    query = """
        SELECT
            CASE
                WHEN warehouse_load >= 85
                    THEN 'High'

                WHEN warehouse_load >= 70
                    THEN 'Medium'

                ELSE 'Low'

            END AS load_category,

            COUNT(*) AS total_orders,

            SUM(is_delayed) AS delayed_orders,

            ROUND(AVG(is_delayed) * 100, 2)
                AS delay_percentage

        FROM orders

        WHERE order_status = 'Delivered'

        GROUP BY load_category

        ORDER BY delay_percentage DESC
    """

    return execute_query(query)


# Display results
if __name__ == "__main__":

    queries = {
        "Overall Performance": overall_performance,
        "City Performance": city_performance,
        "Delivery Partner Performance": partner_performance,
        "Weather Performance": weather_performance,
        "Delayed Order Value": delayed_order_value,
        "Warehouse Performance": warehouse_performance
    }

    for title, function in queries.items():

        print("\n" + "=" * 65)
        print(title)
        print("=" * 65)

        result = function()

        print(result.to_string(index=False))