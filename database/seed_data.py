import pandas as pd
import numpy as np

from faker import Faker
from pathlib import Path


# Reproducibility
SEED = 42

fake = Faker("en_IN")
Faker.seed(SEED)

rng = np.random.default_rng(SEED)


# Dataset configuration
TOTAL_ORDERS = 10000
DELIVERED_ORDERS = 9000
PENDING_ORDERS = 1000


# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset storage location
DATA_DIR = BASE_DIR / "data" / "raw"

# Create directory if it does not exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Output file
OUTPUT_FILE = DATA_DIR / "orders.csv"


# Verify configuration
if __name__ == "__main__":
    print("Dataset Configuration Successful")
    print("Total Orders:", TOTAL_ORDERS)
    print("Delivered Orders:", DELIVERED_ORDERS)
    print("Pending Orders:", PENDING_ORDERS)
    print("Output Path:", OUTPUT_FILE)

# Generate order features

def generate_order_features():

    cities = [
        "Bengaluru", "Mumbai", "Delhi",
        "Chennai", "Hyderabad", "Pune",
        "Kolkata", "Ahmedabad", "Jaipur",
        "Mysuru"
    ]

    categories = [
        "Electronics",
        "Fashion",
        "Groceries",
        "Home Appliances",
        "Furniture",
        "Beauty",
        "Sports",
        "Books"
    ]

    payment_methods = [
        "UPI",
        "Credit Card",
        "Debit Card",
        "COD",
        "Net Banking"
    ]

    delivery_partners = [
        "Courier_A",
        "Courier_B",
        "Courier_C",
        "Courier_D"
    ]

    weather_conditions = [
        "Clear",
        "Cloudy",
        "Rain",
        "Heavy Rain",
        "Storm"
    ]

    traffic_levels = [
        "Low",
        "Medium",
        "High"
    ]

    orders = []

    for i in range(TOTAL_ORDERS):

        order_id = f"ORD{i + 1:05d}"

        customer_city = rng.choice(cities)

        product_category = rng.choice(categories)

        order_value = int(rng.integers(100, 50001))

        payment_method = rng.choice(
            payment_methods,
            p=[0.40, 0.20, 0.10, 0.25, 0.05]
        )

        delivery_partner = rng.choice(delivery_partners)

        distance_km = int(rng.integers(10, 2001))

        warehouse_load = int(rng.integers(20, 101))

        weather_condition = rng.choice(
            weather_conditions,
            p=[0.50, 0.20, 0.15, 0.10, 0.05]
        )

        traffic_level = rng.choice(
            traffic_levels,
            p=[0.30, 0.45, 0.25]
        )

        promised_delivery_days = (
            2 + distance_km // 400
        )

        order = {
            "order_id": order_id,
            "customer_city": customer_city,
            "product_category": product_category,
            "order_value": order_value,
            "payment_method": payment_method,
            "delivery_partner": delivery_partner,
            "distance_km": distance_km,
            "warehouse_load": warehouse_load,
            "weather_condition": weather_condition,
            "traffic_level": traffic_level,
            "promised_delivery_days": promised_delivery_days
        }

        orders.append(order)

    df = pd.DataFrame(orders)

    return df


# Simulate delivery delays

def simulate_delivery(row):

    risk_factors = {
        "Logistics": 0.05
    }

    # Weather risk
    if row["weather_condition"] == "Rain":
        risk_factors["Weather"] = 0.10

    elif row["weather_condition"] == "Heavy Rain":
        risk_factors["Weather"] = 0.25

    elif row["weather_condition"] == "Storm":
        risk_factors["Weather"] = 0.35

    # Traffic risk
    if row["traffic_level"] == "Medium":
        risk_factors["Traffic"] = 0.05

    elif row["traffic_level"] == "High":
        risk_factors["Traffic"] = 0.15

    # Warehouse risk
    if row["warehouse_load"] >= 85:
        risk_factors["Warehouse Overload"] = 0.20

    elif row["warehouse_load"] >= 70:
        risk_factors["Warehouse Overload"] = 0.10

    # Distance risk
    if row["distance_km"] > 1500:
        risk_factors["Long Distance"] = 0.10

    elif row["distance_km"] > 1000:
        risk_factors["Long Distance"] = 0.05

    # Delivery partner risk
    if row["delivery_partner"] == "Courier_D":
        risk_factors["Courier Issue"] = 0.10

    # Calculate total delay probability
    delay_probability = min(
        sum(risk_factors.values()), 0.95
    )

    # Generate random outcome
    is_delayed = int(
        rng.random() < delay_probability
    )

    promised_days = row["promised_delivery_days"]

    if is_delayed == 1:

        extra_days = int(rng.integers(1, 9))

        actual_days = promised_days + extra_days

        reasons = list(risk_factors.keys())

        weights = np.array(
            list(risk_factors.values())
        )

        weights = weights / weights.sum()

        delay_reason = rng.choice(
            reasons,
            p=weights
        )

    else:

        actual_days = max(
            1, promised_days - int(rng.integers(0, 2))
        )

        delay_reason = "None"

    return actual_days, delay_reason, is_delayed
# Generate delivery outcomes

def generate_delivery_outcomes(df):

    df = df.copy()

    reference_date = pd.Timestamp("2026-12-21")

    order_dates = []
    order_statuses = []
    actual_delivery_days = []
    delay_reasons = []
    delay_labels = []

    for index, row in df.iterrows():

        if index < DELIVERED_ORDERS:

            days_ago = int(rng.integers(16, 366))

            order_date = (
                reference_date
                - pd.Timedelta(days=days_ago)
            )

            actual_days, reason, delayed = (
                simulate_delivery(row)
            )

            order_statuses.append("Delivered")
            actual_delivery_days.append(actual_days)
            delay_reasons.append(reason)
            delay_labels.append(delayed)

        else:

            days_ago = int(
                rng.integers(
                    0, row["promised_delivery_days"]
                )
            )

            order_date = (
                reference_date
                - pd.Timedelta(days=days_ago)
            )

            order_statuses.append("Pending")
            actual_delivery_days.append(None)
            delay_reasons.append(None)
            delay_labels.append(None)

        order_dates.append(order_date)

    df["order_date"] = order_dates

    df["order_status"] = order_statuses

    df["actual_delivery_days"] = pd.array(
        actual_delivery_days,
        dtype="Int64"
    )

    df["delay_reason"] = delay_reasons

    df["is_delayed"] = pd.array(
        delay_labels,
        dtype="Int64"
    )

    return df
if __name__ == "__main__":

    print("Generating order features...")

    df = generate_order_features()

    print("Generating delivery outcomes...")

    df = generate_delivery_outcomes(df)

    # Separate delivered and pending orders
    delivered = df[
        df["order_status"] == "Delivered"
    ]

    pending = df[
        df["order_status"] == "Pending"
    ]

    # Validate dataset
    assert len(df) == TOTAL_ORDERS
    assert len(delivered) == DELIVERED_ORDERS
    assert len(pending) == PENDING_ORDERS

    assert df["order_id"].is_unique

    assert delivered["is_delayed"].notna().all()
    assert pending["is_delayed"].isna().all()

    assert (
        delivered["is_delayed"]
        == (
            delivered["actual_delivery_days"]
            > delivered["promised_delivery_days"]
        ).astype(int)
    ).all()

    # Save dataset
    df.to_csv(OUTPUT_FILE, index=False)

    print("\nDataset Generated Successfully!")

    print("\nDataset Shape:")
    print(df.shape)

    print("\nOrder Status Distribution:")
    print(df["order_status"].value_counts())

    print("\nDelivery Outcome Distribution:")
    print(delivered["is_delayed"].value_counts())

    delay_rate = delivered["is_delayed"].mean() * 100

    print(f"\nDelay Rate: {delay_rate:.2f}%")

    print("\nDelay Reasons:")
    print(
        delivered.loc[
            delivered["is_delayed"] == 1,
            "delay_reason"
        ].value_counts()
    )

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDataset saved at:")
    print(OUTPUT_FILE)