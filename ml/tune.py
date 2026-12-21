# ============================================================
# AGENTOPS - HYPERPARAMETER TUNING AND CROSS-VALIDATION
# ============================================================

import json
import time

from pathlib import Path

import joblib
import pandas as pd

from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold
)

from ml.preprocess import (
    load_training_data,
    prepare_features,
    split_data,
    RANDOM_STATE
)

from ml.train import (
    build_logistic_model,
    build_gradient_boosting,
    evaluate_model
)


# ============================================================
# 1. PROJECT DIRECTORY CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

EXPERIMENTS_DIR = BASE_DIR / "experiments"

MODELS_DIR = BASE_DIR / "models"


# ============================================================
# 2. CROSS-VALIDATION CONFIGURATION
# ============================================================

def build_cross_validator():

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE
    )

    return cv


# ============================================================
# 3. HYPERPARAMETER CONFIGURATION
# ============================================================

def get_model_configs():

    configs = {

        "Logistic Regression": {

            "model": build_logistic_model(),

            "parameters": {

                "classifier__C": [
                    0.01,
                    0.1,
                    1.0,
                    10.0,
                    100.0
                ],

                "classifier__class_weight": [
                    None,
                    "balanced"
                ]
            }
        },

        "Gradient Boosting": {

            "model": build_gradient_boosting(),

            "parameters": {

                "classifier__n_estimators": [
                    100,
                    150
                ],

                "classifier__learning_rate": [
                    0.05,
                    0.1
                ],

                "classifier__max_depth": [
                    2,
                    3
                ],

                "classifier__min_samples_leaf": [
                    5,
                    15
                ]
            }
        }
    }

    return configs


# ============================================================
# 4. GRID SEARCH FUNCTION
# ============================================================

def tune_model(
    model,
    parameters,
    X_train,
    y_train
):

    cv = build_cross_validator()

    grid_search = GridSearchCV(

        estimator=model,

        param_grid=parameters,

        scoring="average_precision",

        cv=cv,

        n_jobs=4,

        verbose=1,

        refit=True,

        return_train_score=True,

        error_score="raise"
    )

    grid_search.fit(
        X_train,
        y_train
    )

    return grid_search


# ============================================================
# 5. MAIN HYPERPARAMETER TUNING WORKFLOW
# ============================================================

def main():

    print("=" * 65)
    print("AGENTOPS - HYPERPARAMETER TUNING")
    print("=" * 65)

    # Create output directories

    EXPERIMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    MODELS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load dataset

    df = load_training_data()

    X, y = prepare_features(df)

    # Split dataset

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
    print("Reserved Testing Records:", len(X_test))

    # Load model configurations

    configs = get_model_configs()

    results = []

    best_parameters = {}

    # Tune each model

    for model_name, config in configs.items():

        print("\n" + "=" * 65)
        print("Tuning:", model_name)
        print("=" * 65)

        start_time = time.perf_counter()

        # Perform grid search

        search = tune_model(
            config["model"],
            config["parameters"],
            X_train,
            y_train
        )

        elapsed_time = (
            time.perf_counter() - start_time
        )

        # Retrieve best fitted pipeline

        best_model = search.best_estimator_

        best_params = search.best_params_

        best_cv_score = search.best_score_

        best_index = search.best_index_

        # Retrieve cross-validation statistics

        cv_std = search.cv_results_[
            "std_test_score"
        ][best_index]

        cv_train_score = search.cv_results_[
            "mean_train_score"
        ][best_index]

        cv_gap = cv_train_score - best_cv_score

        print("\nBest Hyperparameters:")

        for parameter, value in best_params.items():

            print(f"{parameter}: {value}")

        print(
            f"\nBest CV Average Precision: "
            f"{best_cv_score:.4f}"
        )

        print(
            f"CV Standard Deviation: "
            f"{cv_std:.4f}"
        )

        print(
            f"CV Training Average Precision: "
            f"{cv_train_score:.4f}"
        )

        print(
            f"CV Generalization Gap: "
            f"{cv_gap:.4f}"
        )

        print(
            f"Training Time: "
            f"{elapsed_time:.2f} seconds"
        )

        # Evaluate tuned pipeline on validation data

        metrics = evaluate_model(
            best_model,
            X_val,
            y_val,
            model_name
        )

        metrics["CV Average Precision"] = best_cv_score

        metrics["CV Standard Deviation"] = cv_std

        metrics["CV Train AP"] = cv_train_score

        metrics["CV AP Gap"] = cv_gap

        metrics["Training Time"] = elapsed_time

        results.append(metrics)

        best_parameters[model_name] = best_params

        # Display validation metrics

        print("\nValidation Performance")
        print("-" * 45)

        for metric in [
            "Accuracy",
            "Precision",
            "Recall",
            "F1 Score",
            "ROC AUC",
            "Average Precision"
        ]:

            print(
                f"{metric}: {metrics[metric]:.4f}"
            )

        # Generate file-friendly model name

        file_name = (
            model_name.lower().replace(" ", "_")
        )

        # Save complete cross-validation results

        cv_results = pd.DataFrame(
            search.cv_results_
        )

        cv_results.to_csv(

            EXPERIMENTS_DIR /
            f"{file_name}_cv_results.csv",

            index=False
        )

        # Save tuned model candidate

        model_path = (
            MODELS_DIR /
            f"{file_name}_tuned.joblib"
        )

        joblib.dump(
            best_model,
            model_path
        )

        print("\nTuned model saved at:")

        print(model_path)

    # ========================================================
    # 6. SAVE TUNED MODEL COMPARISON
    # ========================================================

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(

        by="CV Average Precision",

        ascending=False

    ).reset_index(drop=True)

    results_df.to_csv(

        EXPERIMENTS_DIR /
        "tuned_model_comparison.csv",

        index=False
    )

    # Save best hyperparameters

    with open(
        EXPERIMENTS_DIR / "best_parameters.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            best_parameters,
            file,
            indent=4
        )

    print("\n" + "=" * 65)
    print("TUNED MODEL COMPARISON")
    print("=" * 65)

    comparison_columns = [
        "Model",
        "CV Average Precision",
        "CV Standard Deviation",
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

    # ========================================================
    # 7. DISPLAY LEADING MODEL
    # ========================================================

    best_candidate = results_df.iloc[0]

    print("\n" + "=" * 65)
    print("LEADING MODEL BY CROSS-VALIDATION")
    print("=" * 65)

    print(
        f"Model: {best_candidate['Model']}"
    )

    print(
        f"CV Average Precision: "
        f"{best_candidate['CV Average Precision']:.4f}"
    )

    print(
        f"Validation Average Precision: "
        f"{best_candidate['Average Precision']:.4f}"
    )

    print("\nTest dataset remains reserved for final evaluation.")

    print("\nHyperparameter tuning completed successfully!")


# ============================================================
# 8. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()