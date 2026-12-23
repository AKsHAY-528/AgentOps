from pathlib import Path
from importlib.metadata import version

import json
import shutil
import sqlite3

import joblib
import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

CLOUD_DIR = ROOT_DIR / "cloud"

ASSETS_DIR = CLOUD_DIR / "assets"

DATABASE_PATH = ROOT_DIR / "database" / "agentops.db"

MODEL_PATH = ROOT_DIR / "models" / "delay_model.joblib"

CONFIG_PATH = ROOT_DIR / "models" / "model_config.json"


# ============================================================
# 2. APPROVED SYNTHETIC DATA COLUMNS
# ============================================================

EXPORT_COLUMNS = [

    "order_id",
    "order_value",
    "distance_km",
    "warehouse_load",
    "customer_city",
    "product_category",
    "payment_method",
    "delivery_partner",
    "weather_condition",
    "traffic_level",
    "order_status",
    "is_delayed"

]


# ============================================================
# 3. VERIFY REQUIRED FILES
# ============================================================

def verify_files():

    required_files = [

        DATABASE_PATH,
        MODEL_PATH,
        CONFIG_PATH

    ]

    for file in required_files:

        if not file.is_file():

            raise FileNotFoundError(
                f"Required file missing: {file}"
            )

        print(f"[OK] {file.name}")


# ============================================================
# 4. LOAD BUSINESS DATA
# ============================================================

def load_orders():

    connection = sqlite3.connect(
        DATABASE_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    try:

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            """
        ).fetchall()

        matching_tables = []

        for row in tables:

            table = row[0]

            safe_table = table.replace('"', '""')

            columns = connection.execute(
                f'PRAGMA table_info("{safe_table}")'
            ).fetchall()

            column_names = {
                column[1] for column in columns
            }

            if set(EXPORT_COLUMNS).issubset(column_names):

                matching_tables.append(safe_table)

        if len(matching_tables) != 1:

            raise ValueError(
                "Expected exactly one matching orders table. "
                f"Found: {matching_tables}"
            )

        table_name = matching_tables[0]

        print(f"\nOrders table: {table_name}")

        selected_columns = ", ".join(
            f'"{column}"' for column in EXPORT_COLUMNS
        )

        query = (
            f'SELECT {selected_columns} '
            f'FROM "{table_name}"'
        )

        df = pd.read_sql_query(
            query,
            connection
        )

        return df

    finally:

        connection.close()


# ============================================================
# 5. VALIDATE DATASET
# ============================================================

def validate_dataset(df):

    delivered = df[
        df["order_status"] == "Delivered"
    ]

    pending = df[
        df["order_status"] == "Pending"
    ]

    print("\nDATASET VERIFICATION")

    print("Total Orders:", len(df))

    print("Delivered Orders:", len(delivered))

    print("Pending Orders:", len(pending))

    print("Delayed Orders:", int(delivered["is_delayed"].sum()))

    if len(df) != 10000:

        raise ValueError("Unexpected total order count.")

    if len(delivered) != 9000:

        raise ValueError("Unexpected delivered order count.")

    if len(pending) != 1000:

        raise ValueError("Unexpected pending order count.")

    if df["order_id"].duplicated().any():

        raise ValueError("Duplicate order IDs detected.")

    return pending.copy()


# ============================================================
# 6. VERIFY MODEL
# ============================================================

def verify_model(pending):

    with open(
        CONFIG_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        config = json.load(file)

    if config.get("dataset_type") != "Synthetic":

        raise ValueError(
            "Public deployment requires synthetic data."
        )

    model = joblib.load(MODEL_PATH)

    features = config["features"]

    threshold = config["threshold"]

    X = pending[features]

    probabilities = model.predict_proba(X)[:, 1]

    flagged = int(
        (probabilities >= threshold).sum()
    )

    high_risk = int(
        (probabilities >= 0.60).sum()
    )

    print("\nMODEL VERIFICATION")

    print("Model:", config["model_name"])

    print("Threshold:", threshold)

    print("Flagged Orders:", flagged)

    print("High Risk Orders:", high_risk)

    print(
        "Average Risk:",
        round(probabilities.mean() * 100, 2),
        "%"
    )

    if flagged != 513 or high_risk != 32:

        raise ValueError(
            "Predictions differ from the verified "
            "AgentOps results. Check the model and features."
        )

    print("[OK] Model predictions verified.")


# ============================================================
# 7. EXPORT CLOUD ASSETS
# ============================================================

def export_assets(df):

    ASSETS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        ASSETS_DIR / "orders.csv",
        index=False
    )

    shutil.copy2(
        MODEL_PATH,
        ASSETS_DIR / "delay_model.joblib"
    )

    shutil.copy2(
        CONFIG_PATH,
        ASSETS_DIR / "model_config.json"
    )

    print("\nCLOUD ASSETS EXPORTED")

    for file in ASSETS_DIR.iterdir():

        if file.is_file():

            size = file.stat().st_size / 1024

            print(f"{file.name}: {size:.2f} KB")


# ============================================================
# 8. GENERATE CLOUD DEPENDENCIES
# ============================================================

def generate_requirements():

    packages = [

        "streamlit",
        "pandas",
        "numpy",
        "scikit-learn",
        "scipy",
        "joblib",
        "plotly",
        "reportlab"

    ]

    requirements = []

    for package in packages:

        package_version = version(package)

        requirements.append(
            f"{package}=={package_version}"
        )

    requirements_path = CLOUD_DIR / "requirements.txt"

    requirements_path.write_text(
        "\n".join(requirements) + "\n",
        encoding="utf-8"
    )

    print("\nCLOUD DEPENDENCIES")

    for requirement in requirements:

        print(requirement)


# ============================================================
# 9. MAIN
# ============================================================

def main():

    print("=" * 60)
    print("AGENTOPS - CLOUD DEPLOYMENT PREPARATION")
    print("=" * 60)

    verify_files()

    df = load_orders()

    pending = validate_dataset(df)

    verify_model(pending)

    export_assets(df)

    generate_requirements()

    print("\nCloud deployment assets prepared successfully!")


if __name__ == "__main__":

    main()