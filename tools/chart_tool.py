# ============================================================
# AGENTOPS - AUTOMATED CHART GENERATION
# ============================================================

import json

import matplotlib

# Use a non-interactive backend for automated reporting

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from tools.report_tool import (
    CHARTS_DIR,
    REPORTS_DIR,
    validate_report_data
)


# ============================================================
# 1. CHART CONFIGURATION
# ============================================================

CHART_DPI = 300

FIGURE_SIZE = (10, 6)

COLORS = {

    "primary": "#2563EB",

    "secondary": "#0EA5E9",

    "success": "#16A34A",

    "warning": "#F59E0B",

    "danger": "#DC2626",

    "dark": "#0F172A",

    "gray": "#64748B",

    "grid": "#E2E8F0",

    "background": "#FFFFFF"
}


# ============================================================
# 2. GLOBAL CHART STYLE
# ============================================================

def configure_chart_style():

    plt.rcParams.update({

        "font.family": "DejaVu Sans",

        "font.size": 11,

        "axes.titlesize": 16,

        "axes.titleweight": "bold",

        "axes.labelsize": 11,

        "axes.labelcolor": COLORS["dark"],

        "axes.titlecolor": COLORS["dark"],

        "axes.edgecolor": COLORS["grid"],

        "axes.spines.top": False,

        "axes.spines.right": False,

        "figure.facecolor": COLORS["background"],

        "axes.facecolor": COLORS["background"],

        "xtick.color": COLORS["gray"],

        "ytick.color": COLORS["gray"],

        "grid.color": COLORS["grid"],

        "grid.alpha": 0.7
    })


# ============================================================
# 3. LOAD REPORT DATA
# ============================================================

def load_report_data():

    file_path = REPORTS_DIR / "report_data.json"

    if not file_path.exists():

        raise FileNotFoundError(
            "Report data not found. "
            "Run python -m tools.report_tool first."
        )

    with open(
        file_path,
        "r",
        encoding="utf-8"
    ) as file:

        report_data = json.load(file)

    validate_report_data(report_data)

    return report_data


# ============================================================
# 4. SAVE CHART
# ============================================================

def save_chart(fig, filename):

    CHARTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = CHARTS_DIR / filename

    try:

        fig.tight_layout()

        fig.savefig(

            output_path,

            dpi=CHART_DPI,

            bbox_inches="tight",

            facecolor="white",

            transparent=False
        )

    finally:

        plt.close(fig)

    print(f"[SAVED] {filename}")

    return output_path


# ============================================================
# 5. CITY PERFORMANCE CHART
# ============================================================

def generate_city_chart(report_data):

    df = pd.DataFrame(
        report_data["database"]["city_performance"]
    )

    df = df.sort_values(
        "delay_percentage",
        ascending=True
    )

    fig, ax = plt.subplots(
        figsize=FIGURE_SIZE
    )

    colors = [

        COLORS["danger"]

        if value == df["delay_percentage"].max()

        else COLORS["success"]

        if value == df["delay_percentage"].min()

        else COLORS["primary"]

        for value in df["delay_percentage"]
    ]

    bars = ax.barh(

        df["customer_city"],

        df["delay_percentage"],

        color=colors,

        height=0.65
    )

    ax.set_title(
        "City-wise Delivery Delay Rate",
        pad=20
    )

    ax.set_xlabel("Delay Rate (%)")

    ax.set_ylabel("Customer City")

    ax.grid(
        axis="x",
        linestyle="--"
    )

    ax.set_axisbelow(True)

    ax.set_xlim(
        0,
        max(5, df["delay_percentage"].max() * 1.20)
    )

    ax.bar_label(

        bars,

        labels=[
            f"{value:.2f}%"
            for value in df["delay_percentage"]
        ],

        padding=5,

        fontsize=10,

        fontweight="bold"
    )

    return save_chart(
        fig,
        "city_performance.png"
    )


# ============================================================
# 6. DELIVERY PARTNER PERFORMANCE
# ============================================================

def generate_partner_chart(report_data):

    df = pd.DataFrame(
        report_data["database"]["partner_performance"]
    )

    df = df.sort_values(
        "delay_percentage",
        ascending=False
    )

    fig, ax = plt.subplots(
        figsize=FIGURE_SIZE
    )

    colors = [

        COLORS["danger"]

        if value == df["delay_percentage"].max()

        else COLORS["success"]

        if value == df["delay_percentage"].min()

        else COLORS["primary"]

        for value in df["delay_percentage"]
    ]

    bars = ax.bar(

        df["delivery_partner"],

        df["delay_percentage"],

        color=colors,

        width=0.55
    )

    ax.set_title(
        "Delivery Partner Performance",
        pad=20
    )

    ax.set_xlabel("Delivery Partner")

    ax.set_ylabel("Delay Rate (%)")

    ax.grid(
        axis="y",
        linestyle="--"
    )

    ax.set_axisbelow(True)

    ax.set_ylim(
        0,
        max(5, df["delay_percentage"].max() * 1.25)
    )

    ax.bar_label(

        bars,

        labels=[
            f"{value:.2f}%"
            for value in df["delay_percentage"]
        ],

        padding=5,

        fontsize=11,

        fontweight="bold"
    )

    return save_chart(
        fig,
        "partner_performance.png"
    )


# ============================================================
# 7. WEATHER IMPACT CHART
# ============================================================

def generate_weather_chart(report_data):

    df = pd.DataFrame(
        report_data["database"]["weather_performance"]
    )

    df = df.sort_values(
        "delay_percentage",
        ascending=False
    )

    weather_colors = {

        "Storm": "#DC2626",

        "Heavy Rain": "#EA580C",

        "Rain": "#F59E0B",

        "Cloudy": "#64748B",

        "Clear": "#16A34A"
    }

    colors = [

        weather_colors.get(
            weather,
            COLORS["primary"]
        )

        for weather in df["weather_condition"]
    ]

    fig, ax = plt.subplots(
        figsize=FIGURE_SIZE
    )

    bars = ax.bar(

        df["weather_condition"],

        df["delay_percentage"],

        color=colors,

        width=0.60
    )

    ax.set_title(
        "Delivery Delay Rate by Weather Condition",
        pad=20
    )

    ax.set_xlabel("Weather Condition")

    ax.set_ylabel("Delay Rate (%)")

    ax.grid(
        axis="y",
        linestyle="--"
    )

    ax.set_axisbelow(True)

    ax.set_ylim(
        0,
        max(5, df["delay_percentage"].max() * 1.25)
    )

    ax.bar_label(

        bars,

        labels=[
            f"{value:.2f}%"
            for value in df["delay_percentage"]
        ],

        padding=5,

        fontsize=11,

        fontweight="bold"
    )

    return save_chart(
        fig,
        "weather_impact.png"
    )


# ============================================================
# 8. WAREHOUSE PERFORMANCE CHART
# ============================================================

def generate_warehouse_chart(report_data):

    df = pd.DataFrame(
        report_data["database"]["warehouse_performance"]
    )

    category_order = [

        "Low",

        "Medium",

        "High"
    ]

    df["load_category"] = pd.Categorical(

        df["load_category"],

        categories=category_order,

        ordered=True
    )

    df = df.sort_values(
        "load_category"
    )

    warehouse_colors = {

        "Low": COLORS["success"],

        "Medium": COLORS["warning"],

        "High": COLORS["danger"]
    }

    colors = [

        warehouse_colors.get(
            category,
            COLORS["primary"]
        )

        for category in df["load_category"]
    ]

    fig, ax = plt.subplots(
        figsize=FIGURE_SIZE
    )

    bars = ax.bar(

        df["load_category"].astype(str),

        df["delay_percentage"],

        color=colors,

        width=0.50
    )

    ax.set_title(
        "Warehouse Load vs Delivery Delay Rate",
        pad=20
    )

    ax.set_xlabel("Warehouse Load")

    ax.set_ylabel("Delay Rate (%)")

    ax.grid(
        axis="y",
        linestyle="--"
    )

    ax.set_axisbelow(True)

    ax.set_ylim(
        0,
        max(5, df["delay_percentage"].max() * 1.25)
    )

    ax.bar_label(

        bars,

        labels=[
            f"{value:.2f}%"
            for value in df["delay_percentage"]
        ],

        padding=5,

        fontsize=11,

        fontweight="bold"
    )

    return save_chart(
        fig,
        "warehouse_performance.png"
    )


# ============================================================
# 9. ML RISK DISTRIBUTION DONUT CHART
# ============================================================

def generate_risk_distribution_chart(report_data):

    risk = report_data["predictions"]["risk_summary"]

    labels = [

        "High Risk",

        "Medium Risk",

        "Low Risk"
    ]

    values = [

        risk["high_risk_orders"],

        risk["medium_risk_orders"],

        risk["low_risk_orders"]
    ]

    colors = [

        COLORS["danger"],

        COLORS["warning"],

        COLORS["success"]
    ]

    total_orders = sum(values)

    if total_orders == 0:

        raise ValueError(
            "No pending orders available for risk distribution."
        )

    fig, ax = plt.subplots(
        figsize=(10, 6)
    )

    wedges, _ = ax.pie(

        values,

        colors=colors,

        startangle=90,

        counterclock=False,

        wedgeprops={

            "width": 0.35,

            "edgecolor": "white",

            "linewidth": 3
        }
    )

    # Display total pending orders in the center

    ax.text(

        0,

        0.07,

        f"{total_orders:,}",

        ha="center",

        va="center",

        fontsize=28,

        fontweight="bold",

        color=COLORS["dark"]
    )

    ax.text(

        0,

        -0.15,

        "Pending Orders",

        ha="center",

        va="center",

        fontsize=11,

        color=COLORS["gray"]
    )

    legend_labels = [

        f"{label}: {value:,} "
        f"({value / total_orders * 100:.1f}%)"

        for label, value in zip(labels, values)
    ]

    ax.legend(

        wedges,

        legend_labels,

        title="Risk Categories",

        loc="center left",

        bbox_to_anchor=(1.0, 0.5),

        frameon=False,

        fontsize=11
    )

    ax.set_title(
        "ML Predicted Delivery Risk Distribution",
        pad=20
    )

    ax.set_aspect("equal")

    return save_chart(
        fig,
        "risk_distribution.png"
    )


# ============================================================
# 10. TOP 10 RISKY ORDERS
# ============================================================

def generate_top_risk_chart(report_data):

    df = pd.DataFrame(
        report_data["predictions"]["top_risk_orders"]
    )

    if df.empty:

        raise ValueError(
            "No predicted orders available."
        )

    df = df.nlargest(
        10,
        "risk_percentage"
    )

    df = df.sort_values(
        "risk_percentage",
        ascending=True
    )

    fig, ax = plt.subplots(
        figsize=FIGURE_SIZE
    )

    risk_colors = {

        "High": COLORS["danger"],

        "Medium": COLORS["warning"],

        "Low": COLORS["success"]
    }

    colors = [

        risk_colors.get(
            level,
            COLORS["primary"]
        )

        for level in df["risk_level"]
    ]

    bars = ax.barh(

        df["order_id"],

        df["risk_percentage"],

        color=colors,

        height=0.65
    )

    ax.set_title(
        "Top 10 Orders by Predicted Delay Risk",
        pad=20
    )

    ax.set_xlabel("Predicted Delay Risk (%)")

    ax.set_ylabel("Order ID")

    ax.set_xlim(0, 112)

    ax.set_xticks(
        range(0, 101, 20)
    )

    ax.grid(
        axis="x",
        linestyle="--"
    )

    ax.set_axisbelow(True)

    ax.bar_label(

        bars,

        labels=[
            f"{value:.2f}%"
            for value in df["risk_percentage"]
        ],

        padding=5,

        fontsize=10,

        fontweight="bold"
    )

    return save_chart(
        fig,
        "top_risk_orders.png"
    )


# ============================================================
# 11. GENERATE ALL CHARTS
# ============================================================

def generate_all_charts(report_data=None):

    configure_chart_style()

    if report_data is None:

        report_data = load_report_data()

    else:

        validate_report_data(report_data)

    chart_paths = {

        "city_performance":
            generate_city_chart(report_data),

        "partner_performance":
            generate_partner_chart(report_data),

        "weather_impact":
            generate_weather_chart(report_data),

        "warehouse_performance":
            generate_warehouse_chart(report_data),

        "risk_distribution":
            generate_risk_distribution_chart(report_data),

        "top_risk_orders":
            generate_top_risk_chart(report_data)
    }

    return chart_paths


# ============================================================
# 12. VERIFY GENERATED CHARTS
# ============================================================

def verify_charts(chart_paths):

    print("\n" + "=" * 65)

    print("CHART VERIFICATION")

    print("=" * 65)

    for name, path in chart_paths.items():

        if not path.exists():

            raise FileNotFoundError(
                f"Chart missing: {name}"
            )

        file_size = path.stat().st_size

        if file_size == 0:

            raise ValueError(
                f"Empty chart file: {name}"
            )

        # Confirm that Matplotlib can read the image

        image = plt.imread(path)

        print(

            f"{name:<25}"

            f"{file_size / 1024:>10.2f} KB"

            f"  {image.shape[1]} x {image.shape[0]}"

            f"  [OK]"
        )

    return True


# ============================================================
# 13. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 65)

    print("AGENTOPS - AUTOMATED CHART GENERATION")

    print("=" * 65)

    print("\nLoading report data...")

    report_data = load_report_data()

    print("Report data loaded successfully!")

    print("\nGenerating business visualizations...\n")

    chart_paths = generate_all_charts(
        report_data
    )

    verify_charts(chart_paths)

    print("\n" + "=" * 65)

    print("CHART GENERATION SUMMARY")

    print("=" * 65)

    print(
        "Total Charts Generated:",
        len(chart_paths)
    )

    print(
        "Chart Resolution:",
        f"{CHART_DPI} DPI"
    )

    print(
        "Output Directory:",
        CHARTS_DIR
    )

    print("\nAll charts generated successfully!")


# ============================================================
# 14. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()