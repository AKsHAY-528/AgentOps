# ============================================================
# AGENTOPS - CLOUD DEMONSTRATION
# ============================================================

from pathlib import Path
from datetime import datetime
from io import BytesIO

import json
import re

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AgentOps | AI Operations",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. APPLICATION CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ASSETS_DIR = BASE_DIR / "assets"

DATA_PATH = ASSETS_DIR / "orders.csv"

MODEL_PATH = ASSETS_DIR / "delay_model.joblib"

CONFIG_PATH = ASSETS_DIR / "model_config.json"

APP_VERSION = "1.1.0"

HIGH_RISK_THRESHOLD = 0.60

RISK_COLORS = {

    "High": "#F43F5E",
    "Medium": "#F59E0B",
    "Low": "#22C55E"

}


# ============================================================
# 3. CUSTOM STYLING
# ============================================================

st.markdown(
    """
    <style>

    .stApp {
        background-color: #080F1C;
        color: #E2E8F0;
    }

    [data-testid="stSidebar"] {
        background-color: #0D1626;
    }

    [data-testid="stMetric"] {
        background-color: #111C2E;
        border: 1px solid #26354C;
        padding: 22px;
        border-radius: 16px;
        min-height: 125px;
        transition: all 0.2s ease;
    }

    [data-testid="stMetricValue"] {
        color: #F8FAFC;
        font-weight: 700;
        font-size: 30px;
    }

    [data-testid="stMetricLabel"] {
        color: #A8B6CB;
    }

    h1, h2, h3 {
        color: #F8FAFC;
        font-weight: 700;
    }

    .brand {
        font-size: 32px;
        font-weight: 800;
        color: white;
    }

    .brand span {
        color: #3B82F6;
    }

    .brand-subtitle {
        color: #94A3B8;
        font-size: 12px;
        letter-spacing: 2px;
    }

    .stButton > button {
        border-radius: 10px;
        border: 1px solid #334155;
        font-weight: 600;
    }

    .stButton > button:hover {
        border-color: #3B82F6;
        color: #60A5FA;
    }

    .block-container {
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 4. LOAD APPLICATION RESOURCES
# ============================================================

@st.cache_data(show_spinner=False)
def load_data():

    return pd.read_csv(
        DATA_PATH,
        dtype={"order_id": str}
    )


@st.cache_resource(show_spinner=False)
def load_model():

    return joblib.load(MODEL_PATH)


@st.cache_data(show_spinner=False)
def load_config():

    with open(
        CONFIG_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


# ============================================================
# 5. MACHINE LEARNING PREDICTIONS
# ============================================================

@st.cache_data(show_spinner=False)
def generate_predictions(data, features, threshold):

    model = load_model()

    pending = data[
        data["order_status"] == "Pending"
    ].copy()

    if pending.empty:

        raise ValueError("No pending orders available.")

    X = pending[features]

    probabilities = model.predict_proba(X)[:, 1]

    pending["risk_score"] = probabilities

    pending["risk_percentage"] = (
        probabilities * 100
    ).round(2)

    pending["predicted_delay"] = (
        probabilities >= threshold
    ).astype(int)

    pending["risk_level"] = np.select(

        [
            probabilities >= HIGH_RISK_THRESHOLD,
            probabilities >= threshold
        ],

        [
            "High",
            "Medium"
        ],

        default="Low"
    )

    pending["recommended_action"] = (
        pending["risk_level"].map({

            "High": "Prioritize manual review",
            "Medium": "Monitor delivery progress",
            "Low": "Standard fulfillment"

        })
    )

    return pending.sort_values(
        "risk_score",
        ascending=False
    ).reset_index(drop=True)


# ============================================================
# 6. INITIALIZE APPLICATION
# ============================================================

try:

    df = load_data()

    config = load_config()

    threshold = float(config["threshold"])

    delivered = df[
        df["order_status"] == "Delivered"
    ].copy()

    if delivered.empty:

        raise ValueError("No historical orders found.")

    delivered["is_delayed"] = (
        delivered["is_delayed"].astype(int)
    )

    predictions = generate_predictions(
        df,
        config["features"],
        threshold
    )

except Exception as error:

    st.error(
        f"Application initialization failed: "
        f"{type(error).__name__}"
    )

    st.info(
        "Verify the cloud assets and dependency versions."
    )

    st.stop()


# ============================================================
# 7. BUSINESS METRICS
# ============================================================

total_orders = len(df)

total_delivered = len(delivered)

total_pending = len(predictions)

total_delayed = int(
    delivered["is_delayed"].sum()
)

delay_rate = (
    total_delayed / total_delivered
) * 100

high_risk = int(
    (predictions["risk_level"] == "High").sum()
)

medium_risk = int(
    (predictions["risk_level"] == "Medium").sum()
)

low_risk = int(
    (predictions["risk_level"] == "Low").sum()
)

flagged_orders = high_risk + medium_risk

flagged_rate = (
    flagged_orders / total_pending
) * 100

average_risk = (
    predictions["risk_score"].mean() * 100
)

flagged_value = predictions.loc[
    predictions["predicted_delay"] == 1,
    "order_value"
].sum()

high_risk_value = predictions.loc[
    predictions["risk_level"] == "High",
    "order_value"
].sum()


# ============================================================
# 8. COMMON FUNCTIONS
# ============================================================

def page_header(title, description):

    st.title(title)

    st.caption(description)

    st.write("")


def format_currency(value):

    return f"INR {value:,.0f}"


def performance_analysis(column):

    result = (

        delivered.groupby(column)

        .agg(

            total_orders=("order_id", "count"),

            delayed_orders=("is_delayed", "sum")

        )

        .reset_index()

    )

    result["delay_percentage"] = (

        result["delayed_orders"]
        / result["total_orders"]
        * 100

    ).round(2)

    return result.sort_values(
        "delay_percentage",
        ascending=False
    ).reset_index(drop=True)


def style_chart(fig):

    fig.update_layout(

        template="plotly_dark",

        paper_bgcolor="#111C2E",

        plot_bgcolor="#111C2E",

        font=dict(
            color="#CBD5E1",
            size=13
        ),

        margin=dict(
            l=25,
            r=35,
            t=35,
            b=30
        ),

        height=390

    )

    return fig


def risk_table(data):

    columns = [

        "order_id",
        "customer_city",
        "delivery_partner",
        "order_value",
        "risk_percentage",
        "risk_level",
        "recommended_action"

    ]

    st.dataframe(

        data[columns],

        hide_index=True,

        width="stretch",

        column_config={

            "order_id": "Order ID",

            "customer_city": "City",

            "delivery_partner": "Partner",

            "order_value": st.column_config.NumberColumn(
                "Order Value",
                format="INR %.0f"
            ),

            "risk_percentage": st.column_config.ProgressColumn(
                "Delay Risk (%)",
                min_value=0,
                max_value=100,
                format="%.2f%%"
            ),

            "risk_level": "Risk Level",

            "recommended_action": "Recommended Action"

        }

    )


# ============================================================
# 9. SIDEBAR NAVIGATION
# ============================================================

NAV = ["Home", "Overview", "Business Analytics", "ML Predictions",
       "AI Assistant", "Reports", "Email Automation", "Dataset"]
VIEWS = ["Pending Orders", "Individual Prediction", "Model Performance"]


def navigate(destination, risk="All", view="Pending Orders"):
    st.session_state.page = destination
    if destination == "ML Predictions":
        st.session_state.city = "All"
        st.session_state.risk = risk
        st.session_state.view = view


def tile(key, title, value, explanation, destination, risk="All", view="Pending Orders"):
    st.button(
        f"**{title}  ·  {value} →**  \n{explanation}",
        key="tile_" + key, width="stretch",
        on_click=navigate, args=(destination, risk, view)
    )


st.markdown("""
<style>
[class*="st-key-tile_"] button {
    min-height: 7.4rem; justify-content: flex-start; text-align: left;
    background: #111e33; border: 1px solid #304360; padding: 1rem;
    border-radius: 15px; color: #b9c9df;
}
[class*="st-key-tile_"] button p {text-align:left; line-height:1.55}
[class*="st-key-tile_"] button strong {font-size:1.09rem;color:#f1f6ff}
[class*="st-key-tile_"] button:hover {background:#172f51;border-color:#60a5fa}
.st-key-tile_High button {border-left:4px solid #fb7185}
.st-key-tile_Medium button {border-left:4px solid #fbbf24}
.st-key-tile_Low button {border-left:4px solid #34d399}
.intro {background:linear-gradient(115deg,#102543,#111d31);
    padding:clamp(18px,4vw,40px);border:1px solid #29456a;border-radius:20px}
.intro small {color:#93c5fd;letter-spacing:.13em;font-weight:700}
.intro h1 {font-size:clamp(1.85rem,4vw,3rem);line-height:1.1;padding:.8rem 0}
.intro p {max-width:65ch;color:#d3e0f2;margin:0}
.story,.objective {background:#111c2e;border:1px solid #293b55;border-radius:16px;padding:1.25rem;color:#cbd5e1}
.story {min-height:12rem}
.story h3 {font-size:1.15rem;padding:0 0 .6rem}
.story p {margin:0;line-height:1.6}
.objective {border-left:4px solid #60a5fa;margin-bottom:1rem}
.objective b {color:#93c5fd}
@media(max-width:640px){
    .story {min-height:0}
    [class*="st-key-tile_"] button {min-height:4.6rem;padding:.7rem}
    .block-container {padding-inline:1rem;padding-top:4rem}
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="brand">Agent<span>Ops</span></div>',
                unsafe_allow_html=True)
    st.caption("Delivery operations • Synthetic demo")
    page = st.radio("Navigation", NAV, key="page")
    st.divider()
    st.success("ML model loaded")

    st.info("Public demonstration")

    st.caption(f"AgentOps v{APP_VERSION}")

    st.caption("Synthetic e-commerce dataset")

    st.caption("Powered by Scikit-learn")

    st.markdown(
        "[View GitHub Repository]"
        "(https://github.com/AKsHAY-528/AgentOps)"
    )


# ============================================================
# 10. OVERVIEW PAGE
# ============================================================

def risk_cards():
    for col, level, count, detail in zip(
        st.columns(3), ["High", "Medium", "Low"],
        [high_risk, medium_risk, low_risk],
        [f"{HIGH_RISK_THRESHOLD:.0%} or more. Review first.",
         f"{threshold:.0%} to under {HIGH_RISK_THRESHOLD:.0%}. Monitor progress.",
         f"Below {threshold:.0%}. Follow standard delivery steps."]
    ):
        with col:
            tile(level, level + " risk", f"{count:,}", detail, "ML Predictions", level)


def home_page():
    st.html("""
    <style>
    .intro.ao-hero {overflow:hidden;position:relative;isolation:isolate;
        background:radial-gradient(ellipse at 87% 110%,#184675 0%,transparent 58%),linear-gradient(115deg,#102543,#101c30)}
    .ao-road {position:relative;height:112px;margin:12px 0 0;isolation:isolate}
    .ao-road img {display:block}
    .ao-road .city {position:absolute;bottom:28px;width:100%;height:83px;opacity:.55;z-index:-1}
    .ao-road .lane {position:absolute;bottom:27px;height:3px;left:0;right:0;
        background:repeating-linear-gradient(90deg,#537299 0 6px,transparent 6px 12px)}
    .ao-road .lane:before {content:"";display:block;width:100%;height:100%;
        background:linear-gradient(90deg,#60a5fa,#70ebd4);transform-origin:left;box-shadow:0 0 10px #46cdff66}
    .ao-road .van {position:absolute;bottom:33px;left:100%;width:50px;transform:translateX(-50%)}
    .ao-road .stop {position:absolute;bottom:0;font:600 13px/16px sans-serif;color:#c9dcf6}
    .ao-road .stop:before {content:"";position:absolute;bottom:22px;left:0;width:13px;height:13px;
        border-radius:50%;background:#112540;border:3px solid #84c4ff;box-sizing:border-box}
    .ao-road .mid {left:50%;transform:translateX(-50%);color:#ffdb88}
    .ao-road .mid:before {left:calc(50% - 6.5px);border-color:#fbc45e}
    .ao-road .end {right:0;color:#83f0d6}
    .ao-road .end:before {left:auto;right:0;border-color:#61e5c2}
    .ao-road .track {position:absolute;inset:0 25px}
    @keyframes aoDrive {0%{left:0} 43%,57%{left:50%} 100%{left:100%}}
    @keyframes aoTrail {0%{transform:scaleX(0)} 43%,57%{transform:scaleX(.5)} 100%{transform:scaleX(1)}}
    @keyframes aoPing {from{box-shadow:0 0 0 0 #ffca6899}to{box-shadow:0 0 0 15px #ffca6800}}
    @media(prefers-reduced-motion:no-preference){
      .ao-road .van {animation:aoDrive 4s ease-in-out both}
      .ao-road .lane:before {animation:aoTrail 4s ease-in-out both}
      .ao-road .mid:before {animation:aoPing .85s 1.6s}
      [class*="st-key-tile_nav"] button {transition:transform .18s,background .18s,border-color .18s}
    }
    @media(hover:hover) and (prefers-reduced-motion:no-preference){
      [class*="st-key-tile_nav"] button:hover {transform:translateY(-3px)}
    }
    @media(max-width:520px){
      .ao-road .stop {font-size:11px}
      .ao-road .van {width:40px}
      .ao-road {height:94px}
      .ao-road .city {height:60px}
    }
    </style>
    <div class="intro ao-hero">
      <small>AGENTOPS &nbsp; / &nbsp; E-COMMERCE OPERATIONS</small>
      <h1>Spot potential delivery delays <span style="color:#80baff">before orders are late.</span></h1>
      <p>AgentOps helps delivery teams decide which shipments to check first.
      It uses machine learning to estimate delay risk, compares past delivery
      performance and turns the results into reports and email drafts.</p>
      <div class="ao-road" role="img" aria-label="Illustration of a shipment passing a delay risk check between dispatch and delivery.">
        <img alt="" class="city" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGNsYXNzPSJjaXR5IiB2aWV3Qm94PSIwIDAgODAwIDkwIiBwcmVzZXJ2ZUFzcGVjdFJhdGlvPSJub25lIiBhcmlhLWhpZGRlbj0idHJ1ZSI+CiAgICAgICAgICA8cGF0aCBmaWxsPSIjMjU0OTcxIiBkPSJNMCA5MFY2NUg0NlY0NUg3NVY2OEgxMzJWMjhIMTcyVjlIMjA0VjY4SDI1MlY1NEgyODZWNzBIMzIwVjM5SDM0OVY2NUg0NjJWNTVINTEwVjMwSDU1MFY2MEg1NzNWMTZINjEwVjQ4SDYyOFYzNkg2NjlWNzJINzMwVjUwSDc3MFY2Nkg4MDBWOTBaIi8+CiAgICAgICAgICA8cGF0aCBmaWxsPSIjMTUzMzU1IiBkPSJNMCA5MFY1Nkw0MiAzNEw4NCA1NlY5MEgxMDdWNzBIMTUzVjUwSDE4MlY5MEgyMTVWNjVIMjY4VjkwSDQ4MFY3M0g1MzdWNTJINTc0VjkwSDY0NFY1N0g2OTBWOTBINzI1VjU1TDc2MiAyN0w4MDAgNTVWOTBaIi8+CiAgICAgICAgICA8cGF0aCBzdHJva2U9IiM1MDg0YjIiIHN0cm9rZS13aWR0aD0iNCIgc3Ryb2tlLWRhc2hhcnJheT0iNSA2IiBkPSJNMTgwIDIxaDE5TTE4MCAzMmgxOU0xNDAgNDBoMjRNNTgxIDI3aDIzTTU4MSAzOGgyM001MTggNDFoMjVNNTE5IDUyaDE2TTMyOSA1MGgxNE02NTAgNjhoMzNNMTMgNjNoNTVNNzQ2IDYyaDM1Ii8+CiAgICAgICAgPC9zdmc+">
        <div class="lane"></div>
        <div class="track">
          <img alt="" class="van" src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIGNsYXNzPSJ2YW4iIHZpZXdCb3g9IjAgMCA1MCAzNCIgYXJpYS1oaWRkZW49InRydWUiPgogICAgICAgICAgICA8cmVjdCB4PSIxIiB5PSIyIiB3aWR0aD0iMjkiIGhlaWdodD0iMjQiIHJ4PSIzIiBmaWxsPSIjNjhhZGZmIi8+CiAgICAgICAgICAgIDxwYXRoIGQ9Ik0zMSA5SDQxTDQ5IDE5VjI3SDMxWiIgZmlsbD0iI2M0ZjZlZSIvPgogICAgICAgICAgICA8cGF0aCBmaWxsPSIjMjE0MDY4IiBkPSJNMzQgMTJINDBMNDUgMTlIMzRaIi8+CiAgICAgICAgICAgIDxwYXRoIGZpbGw9IiNmNWZiZmYiIGQ9Ik05IDEySDE4VjhMMjQgMTRMMTggMjBWMTZIOVoiLz4KICAgICAgICAgICAgPGcgZmlsbD0iIzExMjIzZCIgc3Ryb2tlPSIjYmNkY2ZhIiBzdHJva2Utd2lkdGg9IjIuMiI+CiAgICAgICAgICAgICAgPGNpcmNsZSBjeD0iMTEiIGN5PSIyNyIgcj0iNSIvPjxjaXJjbGUgY3g9IjM5IiBjeT0iMjciIHI9IjUiLz4KICAgICAgICAgICAgPC9nPgogICAgICAgICAgPC9zdmc+">
        </div>
        <span class="stop">Dispatch</span><span class="stop mid">Risk check</span><span class="stop end">Delivery</span>
      </div>
    </div>
    """)
    st.write("")
    left, right = st.columns(2)
    left.button("Explore dashboard →", type="primary", width="stretch",
                key="home_dashboard", on_click=navigate, args=("Overview",))
    right.button("Try ML predictions →", width="stretch",
                 key="home_predictions", on_click=navigate, args=("ML Predictions",))
    st.caption("Interactive demo with synthetic orders. Predictions are estimates, and emails stay in preview.")
    st.subheader("Why AgentOps?")
    left, right = st.columns(2)
    for col, label, detail, color in [
        (left, "The business problem", "When hundreds of shipments are in transit, checking each one by hand takes time. A team may only learn about a delay when a customer calls.", "#fbbf24"),
        (right, "The solution", "AgentOps ranks pending orders by estimated risk. A coordinator can open a flagged order, check its route and courier, and decide whether to follow up.", "#34d399")
    ]:
        col.markdown(f'<div class="story" style="border-top:3px solid {color}"><h3>{label}</h3><p>{detail}</p></div>', unsafe_allow_html=True)
    st.write("")
    st.markdown('<div class="objective"><b>Project objective</b> &nbsp; Give teams time to act on potential delays and reduce the work involved in preparing daily updates.</div>', unsafe_allow_html=True)
    st.subheader("How it works")
    steps = [
        ("01", "Analyze", "Compare past delays across cities, couriers and weather conditions.", "#80baff"),
        ("02", "Predict", "Estimate each pending order’s risk using factors such as distance, traffic and warehouse load.", "#b49aff"),
        ("03", "Automate", "Generate a PDF and review a team email before approving or rejecting the draft.", "#34d399")
    ]
    for col, (num, name, detail, color) in zip(st.columns(3), steps):
        col.markdown(f'<div class="story"><h3><span style="color:{color}">{num}</span> &nbsp;{name}</h3><p>{detail}</p></div>', unsafe_allow_html=True)
    st.divider()
    st.subheader("Explore the platform")
    st.caption("Select a card to open that part of the demo.")
    items = [
        ("Overview", "See order counts, delay rates and the five highest risk scores."),
        ("Business Analytics", "Compare past delays by city, courier, weather or traffic."),
        ("ML Predictions", "Check a pending order and see what the model recommends."),
        ("AI Assistant", "Try preset questions answered by rules using the demo data."),
        ("Reports", "Download a three-page PDF with trends and priority orders."),
        ("Email Automation", "Review an email draft and simulate approval. No email is sent.")
    ]
    for i in range(0, len(items), 2):
        for col, (name, description) in zip(st.columns(2), items[i:i+2]):
            with col:
                tile("nav" + name.replace(" ", ""), name, "Explore", description, name)
    st.subheader("Behind the numbers")
    a, b = st.columns(2)
    with a:
        tile("source", "Synthetic orders", f"{total_orders:,}",
             "See the data source and sample records.", "Dataset")
    with b:
        tile("recall", "Test recall", f"{config['test_metrics']['recall']:.2%}",
             "Share of actual delays detected in the test set. See model results.",
             "ML Predictions", view="Model Performance")


    st.subheader("Built with")
    st.caption("Public demo")
    st.markdown(" · ".join(f"`{name}`" for name in ["Python", "Streamlit", "Pandas", "Scikit-learn", "Plotly", "ReportLab"]))
    st.caption("The full local project also uses")
    st.markdown(" · ".join(f"`{name}`" for name in ["SQL", "FastAPI", "Gemini", "LangGraph", "Docker", "GitHub Actions"]))
    with st.expander("About this demonstration"):
        st.write(f"The dataset contains {total_delivered:,} completed deliveries and {total_pending:,} pending orders. All records are synthetic.")
        st.write(f"The {config['model_name']} model uses {len(config['features'])} inputs. Orders with a score of {threshold:.0%} or higher are flagged for review. Actual outcomes for pending orders are unknown.")
        st.write("The public assistant uses rule-based queries. The local version uses Gemini and LangGraph for tool selection and multi-step workflows. Email approval here is a simulation.")
    st.link_button("View source code on GitHub ↗", "https://github.com/AKsHAY-528/AgentOps", width="stretch")


def dataset_page():
    st.title("About the dataset")
    st.write(f"The demo reads {total_orders:,} synthetic e-commerce orders from "
             f"cloud/assets/orders.csv. {total_delivered:,} have known outcomes and "
             f"{total_pending:,} are waiting for delivery.")
    st.write(f"The {config['model_name']} model uses {len(config['features'])} inputs, "
             "including distance, traffic and weather. A flag means review is recommended.")
    st.caption("A blank delay outcome means the delivery result is unknown.")
    status = st.selectbox("Order status", ["All", "Delivered", "Pending"])
    rows = df if status == "All" else df[df["order_status"] == status]
    st.dataframe(rows, hide_index=True, width="stretch")


def overview_page():
    st.title("Operations overview")
    st.caption("Select a card for the underlying data. Historical rates use delivered orders only.")
    for col, args in zip(st.columns(3), [
        ("total", "Total orders", f"{total_orders:,}", "Browse the synthetic dataset.", "Dataset"),
        ("past", "Delivered", f"{total_delivered:,}", "Compare delivery outcomes.", "Business Analytics"),
        ("late", "Delay rate", f"{delay_rate:.2f}%", f"{total_delayed:,} orders arrived late. View breakdown.", "Business Analytics")
    ]):
        with col:
            tile(*args)
    st.subheader("Pending deliveries")
    for col, args in zip(st.columns(3), [
        ("pending", "Pending", f"{total_pending:,}", "View all orders awaiting delivery.", "ML Predictions"),
        ("flag", "Flagged", f"{flagged_rate:.2f}%", f"{flagged_orders:,} medium and high-risk orders.", "ML Predictions", "Flagged"),
        ("avg", "Average risk", f"{average_risk:.2f}%", "Mean predicted risk. Compare individual scores.", "ML Predictions")
    ]):
        with col:
            tile(*args)
    risk_cards()
    st.divider()
    left, right = st.columns(2)

    with left:

        st.subheader("Delivery Partner Performance")

        partners = performance_analysis(
            "delivery_partner"
        )

        fig = px.bar(

            partners,

            x="delay_percentage",

            y="delivery_partner",

            orientation="h",

            color="delay_percentage",

            color_continuous_scale=[
                "#3B82F6",
                "#F43F5E"
            ],

            text="delay_percentage",

            labels={

                "delay_percentage": "Delay Rate (%)",

                "delivery_partner": "Partner"

            }

        )

        fig.update_traces(

            texttemplate="%{text:.2f}%",

            textposition="outside"

        )

        fig.update_yaxes(autorange="reversed")

        fig.update_xaxes(
            range=[
                0,
                partners["delay_percentage"].max() * 1.25
            ]
        )

        fig.update_layout(
            coloraxis_showscale=False
        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    with right:

        st.subheader("Predicted Risk Distribution")

        risk_df = pd.DataFrame({

            "Risk": ["High", "Medium", "Low"],

            "Orders": [
                high_risk,
                medium_risk,
                low_risk
            ]

        })

        fig = px.pie(

            risk_df,

            names="Risk",

            values="Orders",

            color="Risk",

            color_discrete_map=RISK_COLORS,

            hole=0.65

        )

        fig.add_annotation(

            text=f"{total_pending:,}<br>Orders",

            x=0.5,

            y=0.5,

            font_size=20,

            showarrow=False

        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    st.subheader("Top 5 Orders Requiring Attention")

    risk_table(predictions.head(5))

    st.info(

        "Historical delays are observed outcomes. "
        "Predicted risks are estimates and require review."

    )


# ============================================================
# 11. BUSINESS ANALYTICS PAGE
# ============================================================

def analytics_page():

    page_header(

        "Business Analytics",

        "Explore historical delivery performance "
        "across operational factors."

    )

    dimensions = {

        "Customer City": "customer_city",

        "Delivery Partner": "delivery_partner",

        "Weather Condition": "weather_condition",

        "Traffic Level": "traffic_level",

        "Product Category": "product_category",

        "Payment Method": "payment_method",

        "Warehouse Load": "warehouse_category"

    }

    selected = st.selectbox(

        "Select analysis category",

        list(dimensions.keys())

    )

    column = dimensions[selected]

    analysis_data = delivered.copy()

    if column == "warehouse_category":

        analysis_data[column] = pd.cut(

            analysis_data["warehouse_load"],

            bins=[-np.inf, 60, 80, np.inf],

            labels=["Low", "Medium", "High"]

        )

        st.caption(
            "Demo warehouse bands: Low ≤60, "
            "Medium 61–80, High >80."
        )

    result = (

        analysis_data.groupby(
            column,
            observed=True
        )

        .agg(

            Total_Orders=("order_id", "count"),

            Delayed_Orders=("is_delayed", "sum")

        )

        .reset_index()

    )

    result["Delay_Rate"] = (

        result["Delayed_Orders"]
        / result["Total_Orders"]
        * 100

    ).round(2)

    result = result.sort_values(

        "Delay_Rate",

        ascending=False

    ).reset_index(drop=True)

    highest = result.iloc[0]

    lowest = result.iloc[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Highest Delay Rate",
        f"{highest['Delay_Rate']:.2f}%"
    )

    col2.metric(
        "Lowest Delay Rate",
        f"{lowest['Delay_Rate']:.2f}%"
    )

    col3.metric(
        "Overall Delay Rate",
        f"{delay_rate:.2f}%"
    )

    st.write("")

    fig = px.bar(

        result,

        x=column,

        y="Delay_Rate",

        color="Delay_Rate",

        color_continuous_scale=[
            "#22C55E",
            "#F59E0B",
            "#F43F5E"
        ],

        text="Delay_Rate",

        labels={

            column: selected,

            "Delay_Rate": "Delay Rate (%)"

        }

    )

    fig.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside"
    )

    fig.update_yaxes(
        range=[0, result["Delay_Rate"].max() * 1.2]
    )

    fig.update_layout(
        coloraxis_showscale=False
    )

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

    st.subheader("Detailed Analysis")

    st.dataframe(
        result,
        hide_index=True,
        width="stretch"
    )

    st.subheader("Key Observations")

    st.warning(

        f"{highest[column]} recorded the highest "
        f"historical delay rate of "
        f"{highest['Delay_Rate']:.2f}%."

    )

    st.success(

        f"{lowest[column]} recorded the lowest "
        f"historical delay rate of "
        f"{lowest['Delay_Rate']:.2f}%."

    )

    st.download_button(

        "Download Analytics CSV",

        data=result.to_csv(index=False),

        file_name="business_analytics.csv",

        mime="text/csv"

    )


# ============================================================
# 12. ML PREDICTIONS PAGE
# ============================================================

def predictions_page():
    st.title("ML predictions")
    st.caption("Select a risk group to see matching orders across all cities. "
               "Percentages show estimated chances of delay.")
    risk_cards()
    view = st.radio("Explore predictions", VIEWS, horizontal=True, key="view")
    if view == VIEWS[0]:
        cities = sorted(

            predictions["customer_city"]
            .dropna()
            .unique()
            .tolist()

        )

        col1, col2 = st.columns(2)

        city = col1.selectbox(

            "Customer City",

            ["All"] + cities, key="city"

        )

        risk = col2.selectbox(

            "Risk Level",

            ["All", "High", "Medium", "Low", "Flagged"], key="risk"

        )

        filtered = predictions.copy()

        if city != "All":

            filtered = filtered[
                filtered["customer_city"] == city
            ]

        if risk == "Flagged":
            filtered = filtered[filtered["predicted_delay"] == 1]
        elif risk != "All":

            filtered = filtered[
                filtered["risk_level"] == risk
            ]

        st.write(f"Matching orders: {len(filtered)}")

        risk_table(filtered)

        st.download_button(

            "Download Predictions",

            data=filtered.to_csv(index=False),

            file_name="order_predictions.csv",

            mime="text/csv"

        )

    elif view == VIEWS[1]:

        order_id = st.selectbox(

            "Select Pending Order ID",

            predictions["order_id"].tolist()

        )

        order = predictions[
            predictions["order_id"] == order_id
        ].iloc[0]

        st.subheader("Order Information")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Customer City",
            order["customer_city"]
        )

        col2.metric(
            "Delivery Partner",
            order["delivery_partner"]
        )

        col3.metric(
            "Order Value",
            format_currency(order["order_value"])
        )

        st.write("")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Distance",
            f"{order['distance_km']} km"
        )

        col2.metric(
            "Weather",
            order["weather_condition"]
        )

        col3.metric(
            "Traffic",
            order["traffic_level"]
        )

        st.divider()

        st.subheader("Prediction Result")

        probability = float(order["risk_score"])

        st.progress(probability)

        st.metric(
            "Predicted Delay Risk",
            f"{probability * 100:.2f}%"
        )

        message = (

            f"{order['risk_level']} Risk — "
            f"{order['recommended_action']}"

        )

        if order["risk_level"] == "High":

            st.error(message)

        elif order["risk_level"] == "Medium":

            st.warning(message)

        else:

            st.success(message)

    elif view == VIEWS[2]:

        metrics = config["test_metrics"]

        st.subheader(config["model_name"])

        st.caption(
            f"Model Version: {config['model_version']}"
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Accuracy",
            f"{metrics['accuracy']:.2%}"
        )

        col2.metric(
            "Precision",
            f"{metrics['precision']:.2%}"
        )

        col3.metric(
            "Recall",
            f"{metrics['recall']:.2%}"
        )

        st.write("")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "F1 Score",
            f"{metrics['f1_score']:.4f}"
        )

        col2.metric(
            "ROC AUC",
            f"{metrics['roc_auc']:.4f}"
        )

        col3.metric(
            "Classification Threshold",
            threshold
        )

        st.info(

            "The classification threshold was optimized "
            "to improve delayed order detection. This "
            "increases recall while introducing additional "
            "false alerts."

        )

        st.subheader("Confusion Matrix")

        matrix = [

            [
                metrics["true_negatives"],
                metrics["false_positives"]
            ],

            [
                metrics["false_negatives"],
                metrics["true_positives"]
            ]

        ]

        fig = px.imshow(

            matrix,

            x=["Predicted On Time", "Predicted Delayed"],

            y=["Actual On Time", "Actual Delayed"],

            text_auto=True,

            color_continuous_scale="Blues"

        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )


# ============================================================
# 13. BUSINESS QUESTION ENGINE
# ============================================================

def answer_question(question):

    query = question.lower().strip()

    if not query:

        return "Please enter a business question."

    if any(
        word in query
        for word in ["profit", "salary", "revenue"]
    ):

        return (

            "The requested financial information is "
            "unavailable in this demonstration dataset."

        )

    order_match = re.search(
        r"\bord\d+\b",
        query,
        re.IGNORECASE
    )

    if order_match:

        order_id = order_match.group().upper()

        found = predictions[
            predictions["order_id"] == order_id
        ]

        if found.empty:

            return "Pending order not found."

        order = found.iloc[0]

        return (

            f"**Order:** {order_id}\n\n"

            f"**City:** {order['customer_city']}\n\n"

            f"**Delay risk:** "
            f"{order['risk_percentage']:.2f}%\n\n"

            f"**Risk level:** {order['risk_level']}\n\n"

            f"**Action:** {order['recommended_action']}"

        )

    if "compare" in query and (
        "histor" in query or "pending" in query
    ):

        return (

            f"**Historical delay rate:** {delay_rate:.2f}%\n\n"

            f"**Pending orders flagged:** {flagged_rate:.2f}%\n\n"

            f"**Average predicted risk:** {average_risk:.2f}%\n\n"

            "Historical delays are observed outcomes. "
            "Flagged orders represent predicted risk."

        )

    if "top" in query and (
        "risk" in query or "order" in query
    ):

        match = re.search(
            r"\btop\s+(\d{1,3})\b",
            query
        )

        limit = int(match.group(1)) if match else 5

        limit = max(1, min(limit, 20))

        selected = predictions.copy()

        selected_city = None

        if "worst" in query and "city" in query:

            city_data = performance_analysis(
                "customer_city"
            )

            selected_city = city_data.iloc[0][
                "customer_city"
            ]

        else:

            for city in predictions[
                "customer_city"
            ].unique():

                if str(city).lower() in query:

                    selected_city = city
                    break

        if selected_city:

            selected = selected[
                selected["customer_city"] == selected_city
            ]

        selected = selected.head(limit)

        if selected.empty:

            return "No matching pending orders found."

        response = (

            f"**Top {len(selected)} orders by predicted risk**"

        )

        if selected_city:

            response += f" in {selected_city}"

        response += "\n\n"

        for number, (_, row) in enumerate(
            selected.iterrows(),
            start=1
        ):

            response += (

                f"{number}. {row['order_id']} — "
                f"{row['risk_percentage']:.2f}% "
                f"({row['risk_level']})\n\n"

            )

        return response

    categories = {

        "partner": "delivery_partner",

        "courier": "delivery_partner",

        "city": "customer_city",

        "cities": "customer_city",

        "weather": "weather_condition",

        "traffic": "traffic_level"

    }

    for keyword, column in categories.items():

        if keyword in query:

            result = performance_analysis(column)

            highest = result.iloc[0]

            lowest = result.iloc[-1]

            return (

                f"**Highest historical delay rate**\n\n"

                f"{highest[column]} — "
                f"{highest['delay_percentage']:.2f}%\n\n"

                f"**Lowest historical delay rate**\n\n"

                f"{lowest[column]} — "
                f"{lowest['delay_percentage']:.2f}%"

            )

    if "value" in query and "high" in query:

        return (

            "The total value of high-risk pending orders "
            f"is **{format_currency(high_risk_value)}**. "
            "This is order value, not expected financial loss."

        )

    if any(
        word in query
        for word in ["risk", "pending", "flagged"]
    ):

        return (

            f"**Total pending orders:** {total_pending:,}\n\n"

            f"- High risk: {high_risk:,}\n"

            f"- Medium risk: {medium_risk:,}\n"

            f"- Low risk: {low_risk:,}\n\n"

            f"**Flagged orders:** {flagged_orders:,}\n\n"

            f"**Average predicted risk:** {average_risk:.2f}%"

        )

    if any(
        word in query
        for word in ["delay", "historical", "delivery"]
    ):

        return (

            f"Out of **{total_delivered:,}** historical "
            f"deliveries, **{total_delayed:,}** were delayed."

            f"\n\nHistorical delay rate: **{delay_rate:.2f}%**"

        )

    if "total" in query and "order" in query:

        return (

            f"Total orders: **{total_orders:,}**\n\n"

            f"Delivered: {total_delivered:,}\n\n"

            f"Pending: {total_pending:,}"

        )

    return (

        "I can answer demonstration questions about "
        "delivery partners, cities, weather, historical "
        "delays, pending orders and predicted risks."

    )


# ============================================================
# 14. ASSISTANT PAGE
# ============================================================

def assistant_page():

    page_header(

        "AI Operations Assistant",

        "Explore business data and machine learning predictions."

    )

    st.info(

        "Cloud demo uses rule-based business queries "
        "and live ML predictions. The full Gemini and "
        "LangGraph assistant is available in the Docker version."

    )

    if "messages" not in st.session_state:

        st.session_state.messages = []

    if st.button("Clear Conversation"):

        st.session_state.messages = []

        st.rerun()

    with st.expander("Example business questions"):

        st.markdown(

            """

            - Which delivery partner has the highest delay rate?
            - Which city has the worst delivery performance?
            - Show the top 5 risky orders.
            - Find the worst city and show its top 5 risky orders.
            - Compare historical delays and pending order risks.
            - What is the value of high-risk orders?
            - What is the predicted risk for ORD09597?

            """

        )

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    question = st.chat_input(

        "Ask AgentOps a business question...",

        max_chars=500

    )

    if question:

        with st.chat_message("user"):

            st.write(question)

        answer = answer_question(question)

        with st.chat_message("assistant"):

            st.markdown(answer)

        st.session_state.messages.extend([

            {
                "role": "user",
                "content": question
            },

            {
                "role": "assistant",
                "content": answer
            }

        ])

        st.session_state.messages = (
            st.session_state.messages[-20:]
        )


# ============================================================
# 15. PDF REPORT GENERATION
# ============================================================

def generate_pdf():

    buffer = BytesIO()

    pdf = canvas.Canvas(
        buffer,
        pagesize=A4
    )

    width, height = A4

    pdf.setTitle("AgentOps Business Report")

    def add_header(title, page_number):

        pdf.setFillColor(
            colors.HexColor("#0F172A")
        )

        pdf.rect(
            0,
            height - 100,
            width,
            100,
            fill=1,
            stroke=0
        )

        pdf.setFillColor(colors.white)

        pdf.setFont("Helvetica-Bold", 24)

        pdf.drawString(
            40,
            height - 45,
            "AgentOps"
        )

        pdf.setFont("Helvetica", 13)

        pdf.drawString(
            40,
            height - 72,
            title
        )

        pdf.setFillColor(
            colors.HexColor("#334155")
        )

        pdf.setFont("Helvetica", 9)

        pdf.drawString(
            40,
            30,
            "Synthetic business dataset | AgentOps"
        )

        pdf.drawRightString(
            width - 40,
            30,
            f"Page {page_number}"
        )

    def add_row(label, value, y):

        pdf.setFillColor(
            colors.HexColor("#F1F5F9")
        )

        pdf.roundRect(
            40,
            y - 10,
            width - 80,
            34,
            5,
            fill=1,
            stroke=0
        )

        pdf.setFillColor(
            colors.HexColor("#0F172A")
        )

        pdf.setFont("Helvetica", 11)

        pdf.drawString(
            52,
            y,
            str(label)
        )

        pdf.setFont("Helvetica-Bold", 11)

        pdf.drawRightString(
            width - 52,
            y,
            str(value)
        )

    # Page 1

    add_header("Executive Summary", 1)

    summary = [

        ("Total Orders", f"{total_orders:,}"),

        ("Delivered Orders", f"{total_delivered:,}"),

        ("Delayed Orders", f"{total_delayed:,}"),

        ("Historical Delay Rate", f"{delay_rate:.2f}%"),

        ("Pending Orders", f"{total_pending:,}"),

        ("High-Risk Orders", high_risk),

        ("Medium-Risk Orders", medium_risk),

        ("Low-Risk Orders", low_risk),

        ("Flagged Orders", flagged_orders),

        ("Flagged Order Value", format_currency(flagged_value))

    ]

    y = height - 150

    for label, value in summary:

        add_row(label, value, y)

        y -= 46

    pdf.setFont("Helvetica", 10)

    pdf.drawString(
        40,
        y - 20,
        "Order value does not represent financial loss."
    )

    pdf.showPage()

    # Page 2

    add_header("Historical Delivery Performance", 2)

    y = height - 150

    for column in [
        "delivery_partner",
        "customer_city"
    ]:

        result = performance_analysis(column)

        for _, row in result.head(10).iterrows():

            add_row(

                row[column],

                f"{row['delay_percentage']:.2f}% delayed",

                y

            )

            y -= 43

        y -= 12

    pdf.showPage()

    # Page 3

    add_header("Machine Learning Predictions", 3)

    y = height - 150

    for _, row in predictions.head(10).iterrows():

        add_row(

            row["order_id"],

            f"{row['risk_percentage']:.2f}% risk",

            y

        )

        y -= 45

    pdf.setFont("Helvetica-Bold", 12)

    pdf.drawString(
        40,
        y - 15,
        "Operational Recommendations"
    )

    pdf.setFont("Helvetica", 10)

    pdf.drawString(
        40,
        y - 45,
        "1. Prioritize high-risk orders for manual review."
    )

    pdf.drawString(
        40,
        y - 65,
        "2. Monitor medium-risk orders for delivery issues."
    )

    pdf.drawString(
        40,
        y - 85,
        "3. Review historical partner performance."
    )

    pdf.drawString(
        40,
        y - 120,
        "Predictions are estimates and do not guarantee delays."
    )

    pdf.save()

    return buffer.getvalue()


# ============================================================
# 16. REPORTS PAGE
# ============================================================

def reports_page():

    page_header(

        "Automated Business Reports",

        "Generate and download operational reports."

    )

    st.subheader("Executive Business Report")

    st.markdown(

        """

        The cloud report includes:

        - Executive summary
        - Historical delivery performance
        - Delivery partner analysis
        - City-level delivery analysis
        - Top 10 predicted risk orders
        - Operational recommendations

        """

    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Report Pages", 3)

    col2.metric("Analyzed Orders", f"{total_orders:,}")

    col3.metric("Report Format", "PDF")

    st.write("")

    if st.button(

        "Generate PDF Report",

        type="primary"

    ):

        with st.spinner("Generating report..."):

            st.session_state.report_pdf = generate_pdf()

        st.success("PDF report generated successfully.")

    if "report_pdf" in st.session_state:

        st.download_button(

            "Download PDF Report",

            data=st.session_state.report_pdf,

            file_name="AgentOps_Business_Report.pdf",

            mime="application/pdf"

        )


# ============================================================
# 17. EMAIL AUTOMATION PAGE
# ============================================================

def email_page():

    page_header(

        "Email Automation",

        "Review automated business communication "
        "with human approval."

    )

    st.warning(

        "Demonstration mode. No external emails "
        "will be sent."

    )

    subject = "AgentOps - Delivery Risk Summary"

    body = f"""Dear Operations Team,

Please find the latest delivery performance summary.

Historical Performance

Total delivered orders: {total_delivered:,}
Delayed deliveries: {total_delayed:,}
Historical delay rate: {delay_rate:.2f}%

Pending Order Predictions

Pending orders: {total_pending:,}
High-risk orders: {high_risk:,}
Medium-risk orders: {medium_risk:,}
Low-risk orders: {low_risk:,}

Flagged order value: {format_currency(flagged_value)}

Recommended Actions

1. Review high-risk pending orders.
2. Monitor medium-risk shipments.
3. Investigate recurring delivery delays.

Predicted risks are estimates and should be reviewed
before operational action.

Regards,
AgentOps
AI Business Operations Platform"""

    st.text_input(
        "Subject",
        value=subject,
        disabled=True
    )

    st.text_area(

        "Generated Email Preview",

        value=body,

        height=420,

        disabled=True

    )

    st.subheader("Human Approval")

    col1, col2 = st.columns(2)

    if col1.button(

        "Approve Draft",

        type="primary",

        width="stretch"

    ):

        st.session_state.email_status = "approved"

    if col2.button(

        "Reject Draft",

        width="stretch"

    ):

        st.session_state.email_status = "rejected"

    status = st.session_state.get("email_status")

    if status == "approved":

        st.success(
            "Draft approved in simulation mode. "
            "No email was sent."
        )

        st.download_button(

            "Download Approved Draft",

            data=f"Subject: {subject}\n\n{body}",

            file_name="AgentOps_Email_Draft.txt",

            mime="text/plain"

        )

    elif status == "rejected":

        st.error(
            "Draft rejected. Delivery cancelled."
        )


# ============================================================
# 18. APPLICATION ROUTING
# ============================================================

PAGES = {
    "Home": home_page,
    "Dataset": dataset_page,

    "Overview": overview_page,

    "Business Analytics": analytics_page,

    "ML Predictions": predictions_page,

    "AI Assistant": assistant_page,

    "Reports": reports_page,

    "Email Automation": email_page

}

if page != "Home":
    st.button("← Home", on_click=navigate, args=("Home",))
PAGES[page]()


# ============================================================
# 19. APPLICATION FOOTER
# ============================================================

st.divider()

st.caption(

    f"AgentOps v{APP_VERSION} | "
    f"AI Business Operations Platform | "
    f"Synthetic Dataset | "
    f"{datetime.now().strftime('%d %b %Y')}"

)