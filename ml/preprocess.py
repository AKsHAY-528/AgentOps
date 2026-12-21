import pandas as pd

from sqlalchemy import text

from sklearn.model_selection import train_test_split

from sklearn.preprocessing import (
    StandardScaler,
    OneHotEncoder
)

from sklearn.compose import ColumnTransformer

from sklearn.pipeline import Pipeline

from sklearn.impute import SimpleImputer

from database.connection import engine


# Reproducibility
RANDOM_STATE = 42


# Numerical features
NUMERICAL_FEATURES = [
    "order_value",
    "distance_km",
    "warehouse_load"
]


# Categorical features
CATEGORICAL_FEATURES = [
    "customer_city",
    "product_category",
    "payment_method",
    "delivery_partner",
    "weather_condition",
    "traffic_level"
]


# Combined input features
FEATURES = NUMERICAL_FEATURES + CATEGORICAL_FEATURES


# Target variable
TARGET = "is_delayed"


# Load historical data
def load_training_data():

    query = """
        SELECT *
        FROM orders
        WHERE order_status = 'Delivered'
        AND is_delayed IS NOT NULL
        ORDER BY order_id
    """

    with engine.connect() as connection:

        df = pd.read_sql(
            text(query),
            connection
        )

    return df
# Separate independent and dependent variables

def prepare_features(df):

    X = df[FEATURES].copy()

    y = df[TARGET].astype(int).copy()

    return X, y
# Split dataset into training, validation and testing

def split_data(X, y):

    # 70% training and 30% temporary data

    X_train, X_temp, y_train, y_temp = train_test_split(
        X,
        y,
        test_size=0.30,
        random_state=RANDOM_STATE,
        stratify=y
    )

    # Divide remaining data equally

    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        random_state=RANDOM_STATE,
        stratify=y_temp
    )

    return (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    )
# Create reusable preprocessing pipeline

def build_preprocessor():

    # Numerical preprocessing

    numerical_pipeline = Pipeline(
        steps=[

            (
                "imputer",
                SimpleImputer(strategy="median")
            ),

            (
                "scaler",
                StandardScaler()
            )

        ]
    )


    # Categorical preprocessing

    categorical_pipeline = Pipeline(
        steps=[

            (
                "imputer",
                SimpleImputer(
                    strategy="most_frequent"
                )
            ),

            (
                "encoder",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False
                )
            )

        ]
    )


    # Combine both pipelines

    preprocessor = ColumnTransformer(
        transformers=[

            (
                "numerical",
                numerical_pipeline,
                NUMERICAL_FEATURES
            ),

            (
                "categorical",
                categorical_pipeline,
                CATEGORICAL_FEATURES
            )

        ],

        remainder="drop"
    )

    return preprocessor
if __name__ == "__main__":

    print("Starting ML Preprocessing...\n")

    # Load data

    df = load_training_data()

    print("Dataset Shape:", df.shape)

    # Separate features and target

    X, y = prepare_features(df)

    print("Feature Shape:", X.shape)
    print("Target Shape:", y.shape)

    # Split dataset

    (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    ) = split_data(X, y)

    print("\nDataset Split")

    print("Training:", X_train.shape)
    print("Validation:", X_val.shape)
    print("Testing:", X_test.shape)

    # Check class distribution

    print("\nDelay Percentage")

    print(f"Training: {y_train.mean() * 100:.2f}%")

    print(f"Validation: {y_val.mean() * 100:.2f}%")

    print(f"Testing: {y_test.mean() * 100:.2f}%")

    # Build preprocessor

    preprocessor = build_preprocessor()

    # Fit only on training data

    X_train_processed = preprocessor.fit_transform(
        X_train
    )

    # Transform validation and test data

    X_val_processed = preprocessor.transform(
        X_val
    )

    X_test_processed = preprocessor.transform(
        X_test
    )

    # Display processed shapes

    print("\nProcessed Dataset Shapes")

    print("Training:", X_train_processed.shape)

    print("Validation:", X_val_processed.shape)

    print("Testing:", X_test_processed.shape)

    # Extract feature names

    feature_names = (
        preprocessor.get_feature_names_out()
    )

    print("\nTotal Processed Features:", len(feature_names))

    print("\nProcessed Feature Names:")

    for feature in feature_names:

        print(feature)

    # Verify missing values

    print("\nMissing Values After Preprocessing:")

    print(
        "Training:",
        pd.isna(X_train_processed).sum()
    )

    print(
        "Validation:",
        pd.isna(X_val_processed).sum()
    )

    print(
        "Testing:",
        pd.isna(X_test_processed).sum()
    )

    print("\nPreprocessing completed successfully!")

    