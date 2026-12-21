import pandas as pd

from pathlib import Path
from sqlalchemy import select, func
from sqlalchemy.dialects.sqlite import insert

from database.connection import engine
from database.models import Order, Base


# File configuration
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "raw" / "orders.csv"


# Step 1: Extract data
def extract_data():

    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {CSV_PATH}"
        )

    df = pd.read_csv(
        CSV_PATH,
        keep_default_na=False,
        na_values=[""]
    )

    print("Dataset loaded successfully!")
    print("Dataset shape:", df.shape)

    return df


# Step 2: Transform and validate data
def transform_data(df):

    df = df.copy()

    # Convert date column
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        errors="raise"
    ).dt.date

    # Convert nullable integer columns
    df["actual_delivery_days"] = (
        df["actual_delivery_days"].astype("Int64")
    )

    df["is_delayed"] = (
        df["is_delayed"].astype("Int64")
    )

    # Check duplicate order IDs
    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found!")

    # Check required columns
    required_columns = [
        column.name
        for column in Order.__table__.columns
        if not column.nullable
    ]

    if df[required_columns].isnull().any().any():
        raise ValueError(
            "Missing values in required columns!"
        )

    # Validate delivery outcomes
    delivered = df["order_status"] == "Delivered"
    pending = df["order_status"] == "Pending"

    outcome_columns = [
        "actual_delivery_days",
        "is_delayed"
    ]

    if df.loc[delivered, outcome_columns].isna().any().any():
        raise ValueError("Missing delivery outcomes!")

    if df.loc[pending, outcome_columns].notna().any().any():
        raise ValueError("Unexpected pending outcomes!")

    # Convert missing values to Python None
    df = df.astype(object).where(
        pd.notna(df), None
    )

    print("Data transformation successful!")
    print("Data validation successful!")

    return df


# Step 3: Load data into SQLite
def load_data(df):

    Base.metadata.create_all(bind=engine)

    records = df.to_dict(orient="records")

    statement = insert(Order.__table__)

    statement = statement.on_conflict_do_nothing(
        index_elements=["order_id"]
    )

    with engine.begin() as connection:

        connection.execute(
            statement,
            records
        )

    print("Database loading completed!")


# Step 4: Verify database records
def verify_data():

    with engine.connect() as connection:

        total_orders = connection.execute(
            select(func.count()).select_from(Order)
        ).scalar_one()

        delivered_orders = connection.execute(
            select(func.count())
            .select_from(Order)
            .where(Order.order_status == "Delivered")
        ).scalar_one()

        pending_orders = connection.execute(
            select(func.count())
            .select_from(Order)
            .where(Order.order_status == "Pending")
        ).scalar_one()

        delayed_orders = connection.execute(
            select(func.count())
            .select_from(Order)
            .where(Order.is_delayed == 1)
        ).scalar_one()

    print("\nDatabase Verification")
    print("-------------------------")
    print("Total Orders:", total_orders)
    print("Delivered Orders:", delivered_orders)
    print("Pending Orders:", pending_orders)
    print("Delayed Orders:", delayed_orders)

    if (
        total_orders != 10000
        or delivered_orders != 9000
        or pending_orders != 1000
    ):
        raise ValueError("Unexpected database counts!")

    print("\nDatabase verification successful!")


# Execute ETL pipeline
if __name__ == "__main__":

    print("Starting ETL Pipeline...\n")

    df = extract_data()

    df = transform_data(df)

    load_data(df)

    verify_data()

    print("\nETL Pipeline Completed Successfully!")