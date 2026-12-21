# ============================================================
# AGENTOPS - CLASSIFICATION THRESHOLD OPTIMIZATION
# ============================================================

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    fbeta_score,
    confusion_matrix,
    precision_recall_curve,
    average_precision_score
)

from ml.preprocess import (
    load_training_data,
    prepare_features,
    split_data
)


# ============================================================
# 1. DIRECTORY CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODELS_DIR = BASE_DIR / "models"

EXPERIMENTS_DIR = BASE_DIR / "experiments"

PLOTS_DIR = EXPERIMENTS_DIR / "plots"

MINIMUM_RECALL = 0.70


# ============================================================
# 2. LOAD TUNED MODELS
# ============================================================

def load_models():

    model_files = {

        "Logistic Regression":
            "logistic_regression_tuned.joblib",

        "Gradient Boosting":
            "gradient_boosting_tuned.joblib"
    }

    models = {}

    for model_name, file_name in model_files.items():

        model_path = MODELS_DIR / file_name

        if not model_path.exists():

            raise FileNotFoundError(
                f"Model not found: {model_path}"
            )

        models[model_name] = joblib.load(model_path)

        print(f"Loaded: {model_name}")

    return models


# ============================================================
# 3. EVALUATE A SINGLE THRESHOLD
# ============================================================

def evaluate_threshold(
    y_true,
    y_prob,
    threshold
):

    # Convert probabilities into binary predictions

    y_pred = (
        y_prob >= threshold
    ).astype(int)

    # Confusion matrix

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    ).ravel()

    # Calculate threshold-dependent metrics

    metrics = {

        "Threshold": float(threshold),

        "Accuracy": accuracy_score(
            y_true,
            y_pred
        ),

        "Precision": precision_score(
            y_true,
            y_pred,
            zero_division=0
        ),

        "Recall": recall_score(
            y_true,
            y_pred,
            zero_division=0
        ),

        "F1 Score": f1_score(
            y_true,
            y_pred,
            zero_division=0
        ),

        "F2 Score": fbeta_score(
            y_true,
            y_pred,
            beta=2,
            zero_division=0
        ),

        "TN": int(tn),

        "FP": int(fp),

        "FN": int(fn),

        "TP": int(tp),

        "Total Alerts": int(tp + fp),

        "Alert Rate": float(
            (tp + fp) / len(y_true)
        )
    }

    return metrics


# ============================================================
# 4. SEARCH CLASSIFICATION THRESHOLDS
# ============================================================

def threshold_search(
    y_true,
    y_prob,
    model_name
):

    results = []

    # Evaluate thresholds from 0.00 to 1.00

    thresholds = np.linspace(
        0.00,
        1.00,
        101
    ).round(2)

    for threshold in thresholds:

        metrics = evaluate_threshold(
            y_true,
            y_prob,
            threshold
        )

        metrics["Model"] = model_name

        results.append(metrics)

    results_df = pd.DataFrame(results)

    return results_df


# ============================================================
# 5. IDENTIFY OPTIMAL THRESHOLDS
# ============================================================

def find_optimal_thresholds(results_df):

    # Default threshold

    default = results_df.loc[
        np.isclose(
            results_df["Threshold"],
            0.50
        )
    ].iloc[0]

    # Best F1 score

    best_f1 = results_df.sort_values(
        by=["F1 Score", "Threshold"],
        ascending=[False, False]
    ).iloc[0]

    # Best F2 score

    best_f2 = results_df.sort_values(
        by=["F2 Score", "Threshold"],
        ascending=[False, False]
    ).iloc[0]

    # Thresholds satisfying minimum recall

    eligible = results_df[
        results_df["Recall"] >= MINIMUM_RECALL
    ]

    if eligible.empty:

        raise ValueError(
            "No threshold satisfies the recall target."
        )

    # Highest precision meeting recall requirement

    best_recall = eligible.sort_values(
        by=["Precision", "Recall", "Threshold"],
        ascending=[False, False, False]
    ).iloc[0]

    return {

        "Default": default,

        "Best F1": best_f1,

        "Best F2": best_f2,

        "Recall >= 70%": best_recall
    }


# ============================================================
# 6. PLOT THRESHOLD ANALYSIS
# ============================================================

def plot_threshold_analysis(
    results_df,
    model_name,
    optimal
):

    fig, ax = plt.subplots(
        figsize=(12, 7)
    )

    ax.plot(
        results_df["Threshold"],
        results_df["Precision"],
        label="Precision",
        color="#2563EB",
        linewidth=2.5
    )

    ax.plot(
        results_df["Threshold"],
        results_df["Recall"],
        label="Recall",
        color="#DC2626",
        linewidth=2.5
    )

    ax.plot(
        results_df["Threshold"],
        results_df["F1 Score"],
        label="F1 Score",
        color="#16A34A",
        linewidth=2.5
    )

    ax.plot(
        results_df["Threshold"],
        results_df["F2 Score"],
        label="F2 Score",
        color="#9333EA",
        linewidth=2.5
    )

    # Default classification threshold

    ax.axvline(
        x=0.50,
        color="black",
        linestyle="--",
        label="Default Threshold"
    )

    # Best F1 threshold

    best_f1_threshold = float(
        optimal["Best F1"]["Threshold"]
    )

    ax.axvline(
        x=best_f1_threshold,
        color="#16A34A",
        linestyle="--",
        label=f"Best F1: {best_f1_threshold:.2f}"
    )

    # Best F2 threshold

    best_f2_threshold = float(
        optimal["Best F2"]["Threshold"]
    )

    ax.axvline(
        x=best_f2_threshold,
        color="#9333EA",
        linestyle=":",
        label=f"Best F2: {best_f2_threshold:.2f}"
    )

    ax.set_title(
        f"{model_name} - Threshold Optimization",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Classification Threshold")

    ax.set_ylabel("Metric Score")

    ax.set_xlim(0, 1)

    ax.set_ylim(0, 1.05)

    ax.grid(
        alpha=0.25,
        linestyle="--"
    )

    ax.legend()

    fig.tight_layout()

    file_name = (
        model_name.lower().replace(" ", "_")
    )

    fig.savefig(
        PLOTS_DIR /
        f"{file_name}_threshold_analysis.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ============================================================
# 7. PRECISION-RECALL CURVE
# ============================================================

def plot_precision_recall_curve(
    models,
    X_val,
    y_val
):

    fig, ax = plt.subplots(
        figsize=(11, 7)
    )

    colors = [
        "#2563EB",
        "#DC2626"
    ]

    for i, (model_name, model) in enumerate(
        models.items()
    ):

        y_prob = model.predict_proba(
            X_val
        )[:, 1]

        precision, recall, _ = precision_recall_curve(
            y_val,
            y_prob
        )

        ap = average_precision_score(
            y_val,
            y_prob
        )

        ax.step(
            recall,
            precision,
            where="post",
            label=f"{model_name} (AP={ap:.4f})",
            color=colors[i],
            linewidth=2
        )

    # Baseline positive-class prevalence

    baseline = float(y_val.mean())

    ax.axhline(
        y=baseline,
        color="black",
        linestyle="--",
        label=f"Baseline AP={baseline:.4f}"
    )

    ax.set_title(
        "Precision-Recall Curve Comparison",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Recall")

    ax.set_ylabel("Precision")

    ax.set_xlim(0, 1)

    ax.set_ylim(0, 1.05)

    ax.grid(
        alpha=0.25,
        linestyle="--"
    )

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR /
        "precision_recall_comparison.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ============================================================
# 8. MAIN THRESHOLD OPTIMIZATION WORKFLOW
# ============================================================

def main():

    print("=" * 70)
    print("AGENTOPS - THRESHOLD OPTIMIZATION")
    print("=" * 70)

    EXPERIMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    PLOTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load historical data

    df = load_training_data()

    X, y = prepare_features(df)

    # Reproduce the original validation split

    (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    ) = split_data(X, y)

    print("\nValidation Records:", len(X_val))

    print("Actual Delayed Orders:", int(y_val.sum()))

    print("Reserved Testing Records:", len(X_test))

    # Load previously trained models

    models = load_models()

    all_results = []

    summary = []

    threshold_config = {}

    # Optimize each model

    for model_name, model in models.items():

        print("\n" + "=" * 70)
        print("Optimizing:", model_name)
        print("=" * 70)

        # Predict delay probabilities

        y_prob = model.predict_proba(
            X_val
        )[:, 1]

        # Evaluate threshold grid

        results_df = threshold_search(
            y_val,
            y_prob,
            model_name
        )

        all_results.append(results_df)

        # Identify best thresholds

        optimal = find_optimal_thresholds(
            results_df
        )

        threshold_config[model_name] = {}

        # Display each strategy

        for strategy, row in optimal.items():

            print("\n" + strategy)
            print("-" * 45)

            print(
                f"Threshold: {row['Threshold']:.2f}"
            )

            print(
                f"Accuracy: {row['Accuracy']:.4f}"
            )

            print(
                f"Precision: {row['Precision']:.4f}"
            )

            print(
                f"Recall: {row['Recall']:.4f}"
            )

            print(
                f"F1 Score: {row['F1 Score']:.4f}"
            )

            print(
                f"F2 Score: {row['F2 Score']:.4f}"
            )

            print(
                f"Delays Detected: {int(row['TP'])}"
            )

            print(
                f"Delays Missed: {int(row['FN'])}"
            )

            print(
                f"False Alerts: {int(row['FP'])}"
            )

            print(
                f"Total Alerts: {int(row['Total Alerts'])}"
            )

            print(
                f"Alert Rate: {row['Alert Rate']:.2%}"
            )

            # Store strategy results

            record = row.to_dict()

            record["Strategy"] = strategy

            summary.append(record)

            # Store candidate thresholds

            threshold_config[model_name][strategy] = (
                float(row["Threshold"])
            )

        # Generate threshold visualization

        plot_threshold_analysis(
            results_df,
            model_name,
            optimal
        )

    # ========================================================
    # 9. SAVE COMPLETE EXPERIMENT RESULTS
    # ========================================================

    full_results = pd.concat(
        all_results,
        ignore_index=True
    )

    full_results.to_csv(
        EXPERIMENTS_DIR /
        "threshold_analysis.csv",
        index=False
    )

    summary_df = pd.DataFrame(summary)

    summary_df.to_csv(
        EXPERIMENTS_DIR /
        "optimal_thresholds.csv",
        index=False
    )

    with open(

        EXPERIMENTS_DIR /
        "threshold_config.json",

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(
            threshold_config,
            file,
            indent=4
        )

    # ========================================================
    # 10. GENERATE PRECISION-RECALL CURVE
    # ========================================================

    plot_precision_recall_curve(
        models,
        X_val,
        y_val
    )

    # ========================================================
    # 11. DISPLAY FINAL VALIDATION COMPARISON
    # ========================================================

    print("\n" + "=" * 70)
    print("THRESHOLD STRATEGY COMPARISON")
    print("=" * 70)

    comparison_columns = [
        "Model",
        "Strategy",
        "Threshold",
        "Precision",
        "Recall",
        "F1 Score",
        "F2 Score",
        "Total Alerts"
    ]

    print(
        summary_df[comparison_columns]
        .round(4)
        .to_string(index=False)
    )

    print("\nResults saved in:", EXPERIMENTS_DIR)

    print("Visualizations saved in:", PLOTS_DIR)

    print("\nTest dataset remains reserved.")

    print("\nThreshold optimization completed successfully!")


# ============================================================
# 12. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
    