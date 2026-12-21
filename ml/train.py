# ============================================================
# AGENTOPS - MACHINE LEARNING MODEL TRAINING
# ============================================================

from pathlib import Path

import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier

from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix
)

from ml.preprocess import (
    load_training_data,
    prepare_features,
    split_data,
    build_preprocessor,
    RANDOM_STATE
)


# ============================================================
# 1. MODEL EVALUATION FUNCTION
# ============================================================

def evaluate_model(model, X, y, model_name):

    # Predict class labels
    y_pred = model.predict(X)

    # Predict probability of delayed delivery
    y_prob = model.predict_proba(X)[:, 1]

    # Generate confusion matrix
    tn, fp, fn, tp = confusion_matrix(
        y,
        y_pred,
        labels=[0, 1]
    ).ravel()

    # Calculate evaluation metrics
    results = {

        "Model": model_name,

        "Accuracy": accuracy_score(
            y, y_pred
        ),

        "Precision": precision_score(
            y, y_pred,
            zero_division=0
        ),

        "Recall": recall_score(
            y, y_pred,
            zero_division=0
        ),

        "F1 Score": f1_score(
            y, y_pred,
            zero_division=0
        ),

        "ROC AUC": roc_auc_score(
            y, y_prob
        ),

        "Average Precision": average_precision_score(
            y, y_prob
        ),

        "TN": int(tn),
        "FP": int(fp),
        "FN": int(fn),
        "TP": int(tp)
    }

    return results


# ============================================================
# 2. DUMMY CLASSIFIER - BASELINE MODEL
# ============================================================

def build_dummy_model():

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                build_preprocessor()
            ),
            (
                "classifier",
                DummyClassifier(
                    strategy="most_frequent"
                )
            )
        ]
    )

    return model


# ============================================================
# 3. LOGISTIC REGRESSION
# ============================================================

def build_logistic_model():

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                build_preprocessor()
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    solver="lbfgs",
                    C=1.0,
                    random_state=RANDOM_STATE
                )
            )
        ]
    )

    return model


# ============================================================
# 4. DECISION TREE CLASSIFIER
# ============================================================

def build_decision_tree():

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                build_preprocessor()
            ),
            (
                "classifier",
                DecisionTreeClassifier(
                    criterion="gini",
                    max_depth=6,
                    min_samples_split=20,
                    min_samples_leaf=10,
                    random_state=RANDOM_STATE
                )
            )
        ]
    )

    return model


# ============================================================
# 5. RANDOM FOREST CLASSIFIER
# ============================================================

def build_random_forest():

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                build_preprocessor()
            ),
            (
                "classifier",
                RandomForestClassifier(
                    n_estimators=200,
                    criterion="gini",
                    max_depth=10,
                    min_samples_split=10,
                    min_samples_leaf=5,
                    max_features="sqrt",
                    bootstrap=True,
                    random_state=RANDOM_STATE,
                    n_jobs=-1
                )
            )
        ]
    )

    return model


# ============================================================
# 6. GRADIENT BOOSTING CLASSIFIER
# ============================================================

def build_gradient_boosting():

    model = Pipeline(
        steps=[
            (
                "preprocessor",
                build_preprocessor()
            ),
            (
                "classifier",
                GradientBoostingClassifier(
                    n_estimators=150,
                    learning_rate=0.05,
                    max_depth=3,
                    min_samples_split=10,
                    min_samples_leaf=5,
                    loss="log_loss",
                    subsample=0.8,
                    random_state=RANDOM_STATE
                )
            )
        ]
    )

    return model


# ============================================================
# 7. MAIN TRAINING WORKFLOW
# ============================================================

def main():

    print("=" * 65)
    print("AGENTOPS - MACHINE LEARNING TRAINING")
    print("=" * 65)

    # --------------------------------------------------------
    # 7.1 Load historical dataset
    # --------------------------------------------------------

    df = load_training_data()

    print("\nDataset loaded successfully!")
    print("Dataset Shape:", df.shape)

    # --------------------------------------------------------
    # 7.2 Separate features and target
    # --------------------------------------------------------

    X, y = prepare_features(df)

    print("Feature Shape:", X.shape)
    print("Target Shape:", y.shape)

    # --------------------------------------------------------
    # 7.3 Train, validation and test split
    # --------------------------------------------------------

    (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    ) = split_data(X, y)

    print("\nTraining Records:", len(X_train))
    print("Validation Records:", len(X_val))
    print("Testing Records:", len(X_test))

    # --------------------------------------------------------
    # 7.4 Initialize all machine learning models
    # --------------------------------------------------------

    models = {

        "Dummy Classifier":
            build_dummy_model(),

        "Logistic Regression":
            build_logistic_model(),

        "Decision Tree":
            build_decision_tree(),

        "Random Forest":
            build_random_forest(),

        "Gradient Boosting":
            build_gradient_boosting()
    }

    # Store evaluation results
    results = []

    # --------------------------------------------------------
    # 7.5 Train and evaluate each model
    # --------------------------------------------------------

    for model_name, model in models.items():

        print("\n" + "=" * 65)
        print("Training:", model_name)
        print("=" * 65)

        # Train the complete pipeline
        model.fit(X_train, y_train)

        # Calculate training accuracy
        train_accuracy = model.score(
            X_train,
            y_train
        )

        # Evaluate on validation dataset
        metrics = evaluate_model(
            model,
            X_val,
            y_val,
            model_name
        )

        # ----------------------------------------------------
        # 7.6 Overfitting and generalization analysis
        # ----------------------------------------------------

        # Store training accuracy
        metrics["Train Accuracy"] = train_accuracy

        # Calculate accuracy gap
        metrics["Accuracy Gap"] = (
            train_accuracy - metrics["Accuracy"]
        )

        # Predict training probabilities
        train_prob = model.predict_proba(
            X_train
        )[:, 1]

        # Calculate training ROC-AUC
        train_auc = roc_auc_score(
            y_train,
            train_prob
        )

        # Store training AUC
        metrics["Train AUC"] = train_auc

        # Calculate ROC-AUC generalization gap
        metrics["AUC Gap"] = (
            train_auc - metrics["ROC AUC"]
        )

        # Store model results
        results.append(metrics)

        # ----------------------------------------------------
        # 7.7 Display individual model performance
        # ----------------------------------------------------

        for metric, value in metrics.items():

            if metric == "Model":
                continue

            if metric in ["TN", "FP", "FN", "TP"]:

                print(f"{metric}: {value}")

            else:

                print(f"{metric}: {value:.4f}")

    # --------------------------------------------------------
    # 7.8 Create model comparison DataFrame
    # --------------------------------------------------------

    results_df = pd.DataFrame(results)

    # Rank models based on Average Precision
    results_df = results_df.sort_values(
        by="Average Precision",
        ascending=False
    ).reset_index(drop=True)

    print("\n" + "=" * 65)
    print("MODEL COMPARISON")
    print("=" * 65)

    # Display main evaluation metrics
    comparison_columns = [
        "Model",
        "Accuracy",
        "Precision",
        "Recall",
        "F1 Score",
        "ROC AUC",
        "Average Precision"
    ]

    print(
        results_df[comparison_columns]
        .round(4)
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # 7.9 Display overfitting analysis
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("OVERFITTING AND GENERALIZATION ANALYSIS")
    print("=" * 65)

    overfitting_columns = [
        "Model",
        "Train Accuracy",
        "Accuracy",
        "Accuracy Gap",
        "Train AUC",
        "ROC AUC",
        "AUC Gap"
    ]

    print(
        results_df[overfitting_columns]
        .round(4)
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # 7.10 Display confusion matrix comparison
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("CONFUSION MATRIX COMPARISON")
    print("=" * 65)

    confusion_columns = [
        "Model",
        "TN",
        "FP",
        "FN",
        "TP"
    ]

    print(
        results_df[confusion_columns]
        .to_string(index=False)
    )

    # --------------------------------------------------------
    # 7.11 Save experiment results
    # --------------------------------------------------------

    BASE_DIR = Path(__file__).resolve().parent.parent

    RESULTS_DIR = BASE_DIR / "experiments"

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results_path = RESULTS_DIR / "model_comparison.csv"

    results_df.to_csv(
        results_path,
        index=False
    )

    print("\nModel comparison saved at:")
    print(results_path)

    # --------------------------------------------------------
    # 7.12 Identify best model by Average Precision
    # --------------------------------------------------------

    best_model = results_df.iloc[0]

    print("\n" + "=" * 65)
    print("BEST MODEL BY VALIDATION AVERAGE PRECISION")
    print("=" * 65)

    print(
        f"Model: {best_model['Model']}"
    )

    print(
        f"Accuracy: {best_model['Accuracy']:.4f}"
    )

    print(
        f"Precision: {best_model['Precision']:.4f}"
    )

    print(
        f"Recall: {best_model['Recall']:.4f}"
    )

    print(
        f"F1 Score: {best_model['F1 Score']:.4f}"
    )

    print(
        f"ROC AUC: {best_model['ROC AUC']:.4f}"
    )

    print(
        f"Average Precision: "
        f"{best_model['Average Precision']:.4f}"
    )

    print(
        f"Accuracy Gap: {best_model['Accuracy Gap']:.4f}"
    )

    print(
        f"AUC Gap: {best_model['AUC Gap']:.4f}"
    )

    print("\nModel training completed successfully!")


# ============================================================
# 8. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()