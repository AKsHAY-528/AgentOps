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

    [data-testid="stMetric"]:hover {
        border-color: #3B82F6;
        transform: translateY(-2px);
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

with st.sidebar:

    st.markdown(
        """
        <div class="brand">
            Agent<span>Ops</span>
        </div>

        <div class="brand-subtitle">
            AI OPERATIONS PLATFORM
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    page = st.radio(

        "NAVIGATION",

        [

            "Overview",
            "Business Analytics",
            "ML Predictions",
            "AI Assistant",
            "Reports",
            "Email Automation"

        ]

    )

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

def overview_page():

    page_header(

        "Operations Overview",

        "Delivery performance, predictive insights "
        "and operational intelligence."

    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col2.metric(
        "Delivered Orders",
        f"{total_delivered:,}"
    )

    col3.metric(
        "Historical Delay Rate",
        f"{delay_rate:.2f}%"
    )

    col4.metric(
        "Pending Orders",
        f"{total_pending:,}"
    )

    st.write("")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "High-Risk Orders",
        f"{high_risk:,}"
    )

    col2.metric(
        "Medium-Risk Orders",
        f"{medium_risk:,}"
    )

    col3.metric(
        "Flagged Order Rate",
        f"{flagged_rate:.2f}%"
    )

    col4.metric(
        "Average Predicted Risk",
        f"{average_risk:.2f}%"
    )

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

    page_header(

        "Machine Learning Predictions",

        "Identify potential delivery delays using "
        "the trained classification pipeline."

    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "High Risk",
        high_risk
    )

    col2.metric(
        "Medium Risk",
        medium_risk
    )

    col3.metric(
        "Low Risk",
        low_risk
    )

    st.write("")

    tab1, tab2, tab3 = st.tabs([

        "Pending Orders",

        "Individual Prediction",

        "Model Performance"

    ])

    with tab1:

        cities = sorted(

            predictions["customer_city"]
            .dropna()
            .unique()
            .tolist()

        )

        col1, col2 = st.columns(2)

        city = col1.selectbox(

            "Customer City",

            ["All"] + cities

        )

        risk = col2.selectbox(

            "Risk Level",

            ["All", "High", "Medium", "Low"]

        )

        filtered = predictions.copy()

        if city != "All":

            filtered = filtered[
                filtered["customer_city"] == city
            ]

        if risk != "All":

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

    with tab2:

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

    with tab3:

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

    "Overview": overview_page,

    "Business Analytics": analytics_page,

    "ML Predictions": predictions_page,

    "AI Assistant": assistant_page,

    "Reports": reports_page,

    "Email Automation": email_page

}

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