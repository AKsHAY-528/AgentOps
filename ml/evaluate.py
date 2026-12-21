# ============================================================
# AGENTOPS - FINAL MODEL EVALUATION
# ============================================================

import json
from pathlib import Path

import joblib
import pandas as pd
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    fbeta_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    precision_recall_curve,
    brier_score_loss
)

from sklearn.calibration import calibration_curve

from ml.preprocess import (
    load_training_data,
    prepare_features,
    split_data,
    FEATURES
)


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODELS_DIR = BASE_DIR / "models"

EXPERIMENTS_DIR = BASE_DIR / "experiments"

PLOTS_DIR = EXPERIMENTS_DIR / "plots"

MODEL_NAME = "Logistic Regression"

FINAL_THRESHOLD = 0.24

MODEL_PATH = (
    MODELS_DIR / "logistic_regression_tuned.joblib"
)


# ============================================================
# 2. LOAD SELECTED MODEL
# ============================================================

def load_final_model():

    if not MODEL_PATH.exists():

        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    model = joblib.load(MODEL_PATH)

    return model


# ============================================================
# 3. EVALUATE MODEL PERFORMANCE
# ============================================================

def evaluate_predictions(
    y_true,
    y_prob,
    threshold
):

    y_pred = (
        y_prob >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    ).ravel()

    metrics = {

        "threshold": float(threshold),

        "accuracy": float(
            accuracy_score(y_true, y_pred)
        ),

        "precision": float(
            precision_score(
                y_true,
                y_pred,
                zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                y_true,
                y_pred,
                zero_division=0
            )
        ),

        "f1_score": float(
            f1_score(
                y_true,
                y_pred,
                zero_division=0
            )
        ),

        "f2_score": float(
            fbeta_score(
                y_true,
                y_pred,
                beta=2,
                zero_division=0
            )
        ),

        "roc_auc": float(
            roc_auc_score(y_true, y_prob)
        ),

        "average_precision": float(
            average_precision_score(
                y_true,
                y_prob
            )
        ),

        "brier_score": float(
            brier_score_loss(
                y_true,
                y_prob
            )
        ),

        "true_negatives": int(tn),

        "false_positives": int(fp),

        "false_negatives": int(fn),

        "true_positives": int(tp),

        "total_alerts": int(tp + fp),

        "alert_rate": float(
            (tp + fp) / len(y_true)
        )
    }

    return metrics, y_pred


# ============================================================
# 4. DISPLAY EVALUATION RESULTS
# ============================================================

def display_metrics(metrics):

    for name, value in metrics.items():

        formatted_name = name.replace(
            "_", " "
        ).title()

        if isinstance(value, float):

            print(
                f"{formatted_name}: {value:.4f}"
            )

        else:

            print(
                f"{formatted_name}: {value}"
            )


# ============================================================
# 5. CONFUSION MATRIX VISUALIZATION
# ============================================================

def plot_confusion_matrix(y_true, y_pred):

    cm = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    )

    fig, ax = plt.subplots(
        figsize=(8, 6)
    )

    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        cbar=False,
        linewidths=1,
        annot_kws={"size": 16},
        xticklabels=["On Time", "Delayed"],
        yticklabels=["On Time", "Delayed"],
        ax=ax
    )

    ax.set_title(
        "Final Model - Confusion Matrix",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel("Predicted Label")

    ax.set_ylabel("Actual Label")

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "final_confusion_matrix.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ============================================================
# 6. ROC AND PRECISION-RECALL CURVES
# ============================================================

def plot_evaluation_curves(y_true, y_prob):

    fig, axes = plt.subplots(
        1, 2,
        figsize=(15, 6)
    )

    # ROC Curve

    fpr, tpr, _ = roc_curve(
        y_true,
        y_prob
    )

    auc = roc_auc_score(
        y_true,
        y_prob
    )

    axes[0].plot(
        fpr,
        tpr,
        color="#2563EB",
        linewidth=2.5,
        label=f"ROC-AUC = {auc:.4f}"
    )

    axes[0].plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        color="black",
        label="Random Baseline"
    )

    axes[0].set_title(
        "ROC Curve",
        fontweight="bold"
    )

    axes[0].set_xlabel("False Positive Rate")

    axes[0].set_ylabel("True Positive Rate")

    axes[0].legend()

    axes[0].grid(alpha=0.25)

    # Precision-Recall Curve

    precision, recall, _ = precision_recall_curve(
        y_true,
        y_prob
    )

    ap = average_precision_score(
        y_true,
        y_prob
    )

    axes[1].step(
        recall,
        precision,
        where="post",
        color="#16A34A",
        linewidth=2,
        label=f"Average Precision = {ap:.4f}"
    )

    axes[1].axhline(
        y=float(np.mean(y_true)),
        linestyle="--",
        color="black",
        label="Positive Class Baseline"
    )

    axes[1].set_title(
        "Precision-Recall Curve",
        fontweight="bold"
    )

    axes[1].set_xlabel("Recall")

    axes[1].set_ylabel("Precision")

    axes[1].legend()

    axes[1].grid(alpha=0.25)

    for ax in axes:

        ax.set_xlim(0, 1)

        ax.set_ylim(0, 1.05)

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "final_evaluation_curves.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ============================================================
# 7. PROBABILITY CALIBRATION
# ============================================================

def plot_calibration(y_true, y_prob):

    observed, predicted = calibration_curve(
        y_true,
        y_prob,
        n_bins=10,
        strategy="quantile"
    )

    fig, ax = plt.subplots(
        figsize=(8, 6)
    )

    ax.plot(
        predicted,
        observed,
        marker="o",
        linewidth=2,
        color="#2563EB",
        label="Logistic Regression"
    )

    ax.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        color="black",
        label="Perfect Calibration"
    )

    ax.set_xlabel("Mean Predicted Probability")

    ax.set_ylabel("Observed Delay Frequency")

    ax.set_title(
        "Probability Calibration Curve",
        fontweight="bold"
    )

    ax.set_xlim(0, 1)

    ax.set_ylim(0, 1)

    ax.grid(alpha=0.25)

    ax.legend()

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "final_calibration_curve.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ============================================================
# 8. FEATURE COEFFICIENT ANALYSIS
# ============================================================

def analyze_coefficients(model):

    preprocessor = model.named_steps[
        "preprocessor"
    ]

    classifier = model.named_steps[
        "classifier"
    ]

    feature_names = (
        preprocessor.get_feature_names_out()
    )

    coefficients = classifier.coef_[0]

    coefficient_df = pd.DataFrame({

        "Feature": feature_names,

        "Coefficient": coefficients,

        "Absolute Coefficient": np.abs(
            coefficients
        )
    })

    coefficient_df = coefficient_df.sort_values(
        by="Absolute Coefficient",
        ascending=False
    )

    coefficient_df.to_csv(
        EXPERIMENTS_DIR /
        "feature_coefficients.csv",
        index=False
    )

    print("\nTop 10 Model Coefficients")

    print("-" * 65)

    print(
        coefficient_df.head(10)
        .round(4)
        .to_string(index=False)
    )

    # Select top 15 coefficients for visualization

    top_features = (
        coefficient_df.head(15)
        .sort_values(by="Coefficient")
    )

    colors = [
        "#DC2626" if value > 0
        else "#2563EB"
        for value in top_features["Coefficient"]
    ]

    fig, ax = plt.subplots(
        figsize=(12, 8)
    )

    ax.barh(
        top_features["Feature"],
        top_features["Coefficient"],
        color=colors
    )

    ax.axvline(
        0,
        color="black",
        linewidth=1
    )

    ax.set_title(
        "Top Logistic Regression Coefficients",
        fontsize=15,
        fontweight="bold"
    )

    ax.set_xlabel("Coefficient Value")

    fig.tight_layout()

    fig.savefig(
        PLOTS_DIR / "feature_coefficients.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)


# ============================================================
# 9. SAVE FINAL MODEL AND CONFIGURATION
# ============================================================

def save_final_model(model, metrics):

    model_path = MODELS_DIR / "delay_model.joblib"

    joblib.dump(
        model,
        model_path
    )

    configuration = {

        "model_name": MODEL_NAME,

        "model_version": "1.0.0",

        "threshold": FINAL_THRESHOLD,

        "features": FEATURES,

        "dataset_type": "Synthetic",

        "training_records": 6300,

        "validation_records": 1350,

        "testing_records": 1350,

        "test_metrics": metrics
    }

    with open(

        MODELS_DIR / "model_config.json",

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(
            configuration,
            file,
            indent=4
        )

    print("\nFinal model saved at:")

    print(model_path)

    print("\nModel configuration saved at:")

    print(MODELS_DIR / "model_config.json")


# ============================================================
# 10. MAIN EVALUATION WORKFLOW
# ============================================================

def main():

    print("=" * 65)
    print("AGENTOPS - FINAL MODEL EVALUATION")
    print("=" * 65)

    PLOTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load historical dataset

    df = load_training_data()

    X, y = prepare_features(df)

    # Reproduce original split

    (
        X_train,
        X_val,
        X_test,
        y_train,
        y_val,
        y_test
    ) = split_data(X, y)

    # Load selected model

    model = load_final_model()

    print("\nSelected Model:", MODEL_NAME)

    print("Selected Threshold:", FINAL_THRESHOLD)

    print("Testing Records:", len(X_test))

    # Generate test probabilities

    y_prob = model.predict_proba(
        X_test
    )[:, 1]

    # Evaluate default threshold

    default_metrics, _ = evaluate_predictions(
        y_test,
        y_prob,
        0.50
    )

    print("\n" + "=" * 65)
    print("DEFAULT THRESHOLD - 0.50")
    print("=" * 65)

    display_metrics(default_metrics)

    # Evaluate frozen optimized threshold

    final_metrics, y_pred = evaluate_predictions(
        y_test,
        y_prob,
        FINAL_THRESHOLD
    )

    print("\n" + "=" * 65)
    print("OPTIMIZED THRESHOLD - 0.24")
    print("=" * 65)

    display_metrics(final_metrics)

    # Classification report

    print("\n" + "=" * 65)
    print("FINAL CLASSIFICATION REPORT")
    print("=" * 65)

    print(
        classification_report(
            y_test,
            y_pred,
            labels=[0, 1],
            target_names=[
                "On Time",
                "Delayed"
            ],
            digits=4,
            zero_division=0
        )
    )

    # Baseline Brier score using training prevalence

    baseline_probability = float(
        y_train.mean()
    )

    baseline_brier = brier_score_loss(
        y_test,
        np.full(len(y_test), baseline_probability)
    )

    print(
        f"Baseline Brier Score: "
        f"{baseline_brier:.4f}"
    )

    # Save evaluation results

    comparison = pd.DataFrame([
        default_metrics,
        final_metrics
    ])

    comparison.to_csv(
        EXPERIMENTS_DIR /
        "final_test_results.csv",
        index=False
    )

    # Generate visualizations

    plot_confusion_matrix(
        y_test,
        y_pred
    )

    plot_evaluation_curves(
        y_test,
        y_prob
    )

    plot_calibration(
        y_test,
        y_prob
    )

    # Analyze model coefficients

    analyze_coefficients(model)

    # Save final pipeline

    save_final_model(
        model,
        final_metrics
    )

    # Verify model serialization

    reloaded_model = joblib.load(
        MODELS_DIR / "delay_model.joblib"
    )

    reloaded_probabilities = (
        reloaded_model.predict_proba(X_test)[:, 1]
    )

    np.testing.assert_allclose(
        y_prob,
        reloaded_probabilities
    )

    print("\nModel serialization verified!")

    print("\nFinal evaluation completed successfully!")


# ============================================================
# 11. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()