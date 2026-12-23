# ============================================================
# AGENTOPS - BUSINESS INTELLIGENCE DASHBOARD
# ============================================================

import streamlit as st

import pandas as pd

import plotly.express as px

import plotly.graph_objects as go

from datetime import datetime

from styles import (

    apply_styles,

    page_header,

    section_heading,

    insight_box
)

import api_client as api


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(

    page_title="AgentOps | AI Operations",

    page_icon="📦",

    layout="wide",

    initial_sidebar_state="expanded"
)

apply_styles()


# ============================================================
# 2. COLORS
# ============================================================

BLUE = "#3B82F6"

GREEN = "#22C55E"

RED = "#F43F5E"

ORANGE = "#F59E0B"

PURPLE = "#8B5CF6"

CYAN = "#06B6D4"

BACKGROUND = "#111B2E"


# ============================================================
# 3. SESSION INITIALIZATION
# ============================================================

if "messages" not in st.session_state:

    st.session_state.messages = []

if "report" not in st.session_state:

    st.session_state.report = None

if "draft" not in st.session_state:

    st.session_state.draft = None

if "pdf_bytes" not in st.session_state:

    st.session_state.pdf_bytes = None


# ============================================================
# 4. CHART STYLING
# ============================================================

def style_chart(fig, height=380):

    fig.update_layout(

        height=height,

        paper_bgcolor=BACKGROUND,

        plot_bgcolor=BACKGROUND,

        font=dict(

            family="Arial",

            color="#CBD5E1",

            size=13
        ),

        margin=dict(

            l=25,

            r=35,

            t=45,

            b=35
        ),

        hoverlabel=dict(

            bgcolor="#1E293B",

            font_color="white"
        ),

        legend=dict(

            orientation="h",

            y=-0.15
        )
    )

    fig.update_xaxes(

        gridcolor="#243248",

        zeroline=False
    )

    fig.update_yaxes(

        gridcolor="#243248",

        zeroline=False
    )

    return fig


def show_chart(fig):

    st.plotly_chart(

        fig,

        use_container_width=True,

        config={

            "displaylogo": False
        }
    )


# ============================================================
# 5. SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(

        """
        <div class="brand">
            Agent<span class="brand-accent">Ops</span>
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

    connected = api.check_health()

    if connected:

        st.success("Backend connected")

    else:

        st.error("Backend offline")

    if st.button(

        "Refresh Data",

        use_container_width=True
    ):

        st.cache_data.clear()

        st.rerun()

    st.caption("AgentOps v1.1.0")

    st.caption("Synthetic e-commerce dataset")


# ============================================================
# 6. BACKEND CONNECTION CHECK
# ============================================================

if not connected:

    st.error(

        "Unable to connect to the FastAPI backend."
    )

    st.code(

        "python -m uvicorn api.main:app --reload",

        language="powershell"
    )

    st.stop()


# ============================================================
# 7. OVERVIEW PAGE
# ============================================================

def overview_page():

    page_header(

        "Operations Overview",

        "Delivery performance, predictive insights "
        "and operational intelligence."
    )

    overall = api.get_overall()

    risk = api.get_risk_summary()

    partners = pd.DataFrame(

        api.get_partners()
    )

    delivered = overall["total_delivered"]

    pending = risk["total_pending_orders"]

    total_orders = delivered + pending

    # KPI cards

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(

        "Total Orders",

        f"{total_orders:,}"
    )

    col2.metric(

        "Delivered Orders",

        f"{delivered:,}"
    )

    col3.metric(

        "Historical Delay Rate",

        f"{overall['delay_percentage']:.2f}%"
    )

    col4.metric(

        "Pending Orders",

        f"{pending:,}"
    )

    st.write("")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(

        "High-Risk Orders",

        f"{risk['high_risk_orders']:,}"
    )

    col2.metric(

        "Medium-Risk Orders",

        f"{risk['medium_risk_orders']:,}"
    )

    col3.metric(

        "Flagged Order Rate",

        f"{risk['flagged_order_percentage']:.2f}%"
    )

    col4.metric(

        "Average Predicted Risk",

        f"{risk['average_risk_percentage']:.2f}%"
    )

    # Business charts

    left, right = st.columns([1.2, 1])

    with left:

        section_heading(

            "Delivery Partner Performance"
        )

        partners = partners.sort_values(

            "delay_percentage",

            ascending=True
        )

        fig = px.bar(

            partners,

            x="delay_percentage",

            y="delivery_partner",

            orientation="h",

            text="delay_percentage",

            color="delay_percentage",

            color_continuous_scale=[

                BLUE,

                PURPLE,

                RED
            ],

            labels={

                "delivery_partner": "Partner",

                "delay_percentage": "Delay Rate (%)"
            }
        )

        fig.update_traces(

            texttemplate="%{text:.2f}%",

            textposition="outside",

            cliponaxis=False
        )

        fig.update_layout(

            coloraxis_showscale=False
        )

        fig.update_xaxes(

            range=[

                0,

                partners["delay_percentage"].max() * 1.25
            ]
        )

        show_chart(

            style_chart(fig)
        )

    with right:

        section_heading(

            "Predicted Risk Distribution"
        )

        fig = go.Figure(

            data=[

                go.Pie(

                    labels=[

                        "High Risk",

                        "Medium Risk",

                        "Low Risk"
                    ],

                    values=[

                        risk["high_risk_orders"],

                        risk["medium_risk_orders"],

                        risk["low_risk_orders"]
                    ],

                    hole=0.68,

                    sort=False,

                    marker=dict(

                        colors=[

                            RED,

                            ORANGE,

                            GREEN
                        ]
                    ),

                    textinfo="percent",

                    hovertemplate=(

                        "%{label}<br>"

                        "Orders: %{value}<br>"

                        "%{percent}<extra></extra>"
                    )
                )
            ]
        )

        fig.add_annotation(

            text=f"<b>{pending:,}</b><br>Pending",

            x=0.5,

            y=0.5,

            font_size=20,

            showarrow=False
        )

        show_chart(

            style_chart(fig)
        )

    worst_partner = partners.iloc[-1]

    insight_box(

        f"{worst_partner['delivery_partner']} has the highest "
        f"historical delay rate of "
        f"{worst_partner['delay_percentage']:.2f}%. "

        f"The ML model currently identifies "
        f"{risk['high_risk_orders']} high-risk pending orders "
        f"worth INR {risk['high_risk_order_value']:,.0f}."
    )

    section_heading(

        "Priority Orders for Review"
    )

    orders = pd.DataFrame(

        api.get_top_orders(limit=5)
    )

    st.dataframe(

        orders,

        hide_index=True,

        use_container_width=True
    )


# ============================================================
# 8. BUSINESS ANALYTICS PAGE
# ============================================================

def analytics_page():

    page_header(

        "Business Analytics",

        "Explore historical delivery performance "
        "across operational dimensions."
    )

    analysis = st.selectbox(

        "Select analysis type",

        [

            "City Performance",

            "Delivery Partners",

            "Weather Impact",

            "Warehouse Utilization"
        ]
    )

    options = {

        "City Performance": (

            api.get_cities,

            "customer_city"
        ),

        "Delivery Partners": (

            api.get_partners,

            "delivery_partner"
        ),

        "Weather Impact": (

            api.get_weather,

            "weather_condition"
        ),

        "Warehouse Utilization": (

            api.get_warehouse,

            "load_category"
        )
    }

    function, category = options[analysis]

    df = pd.DataFrame(

        function()
    )

    if df.empty:

        st.info("No analytics data available.")

        return

    df = df.sort_values(

        "delay_percentage",

        ascending=False
    )

    worst = df.iloc[0]

    best = df.iloc[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric(

        "Highest Delay Rate",

        f"{worst['delay_percentage']:.2f}%"
    )

    col2.metric(

        "Lowest Delay Rate",

        f"{best['delay_percentage']:.2f}%"
    )

    col3.metric(

        "Orders Analyzed",

        f"{df['total_orders'].sum():,}"
    )

    section_heading(analysis)

    fig = px.bar(

        df,

        x=category,

        y="delay_percentage",

        color="delay_percentage",

        text="delay_percentage",

        color_continuous_scale=[

            GREEN,

            BLUE,

            RED
        ],

        labels={

            category: analysis,

            "delay_percentage": "Delay Rate (%)"
        }
    )

    fig.update_traces(

        texttemplate="%{text:.2f}%",

        textposition="outside"
    )

    fig.update_layout(

        coloraxis_showscale=False
    )

    fig.update_yaxes(

        range=[

            0,

            max(
                5,
                df["delay_percentage"].max() * 1.2
            )
        ]
    )

    show_chart(

        style_chart(
            fig,
            height=450
        )
    )

    insight_box(

        f"{worst[category]} recorded the highest delay "
        f"rate at {worst['delay_percentage']:.2f}%. "

        f"{best[category]} recorded the lowest delay "
        f"rate at {best['delay_percentage']:.2f}%."
    )

    section_heading("Detailed Performance Data")

    st.dataframe(

        df,

        hide_index=True,

        use_container_width=True
    )

    st.download_button(

        "Download CSV",

        data=df.to_csv(
            index=False
        ).encode("utf-8"),

        file_name="business_analytics.csv",

        mime="text/csv"
    )


# ============================================================
# 9. ML PREDICTION PAGE
# ============================================================

def predictions_page():

    page_header(

        "ML Risk Intelligence",

        "Identify delivery risks using the trained "
        "machine learning pipeline."
    )

    risk = api.get_risk_summary()

    col1, col2, col3 = st.columns(3)

    col1.metric(

        "Flagged Orders",

        f"{risk['total_flagged_orders']:,}"
    )

    col2.metric(

        "High-Risk Order Value",

        f"₹{risk['high_risk_order_value']:,.0f}"
    )

    col3.metric(

        "Flagged Order Value",

        f"₹{risk['flagged_order_value']:,.0f}"
    )

    st.caption(

        "Order values represent transaction amounts. "
        "They do not measure expected financial losses."
    )

    tab1, tab2 = st.tabs([

        "Risk Explorer",

        "Individual Prediction"
    ])

    with tab1:

        cities = sorted([

            row["customer_city"]

            for row in api.get_cities()
        ])

        left, right = st.columns(2)

        with left:

            selected_city = st.selectbox(

                "Customer City",

                ["All Cities"] + cities
            )

        with right:

            limit = st.slider(

                "Number of Orders",

                1,

                20,

                10
            )

        city = (

            None

            if selected_city == "All Cities"

            else selected_city
        )

        df = pd.DataFrame(

            api.get_top_orders(

                limit=limit,

                city=city
            )
        )

        if df.empty:

            st.info("No pending orders available.")

        else:

            df = df.sort_values(

                "risk_percentage",

                ascending=True
            )

            fig = px.bar(

                df,

                x="risk_percentage",

                y="order_id",

                orientation="h",

                color="risk_level",

                text="risk_percentage",

                color_discrete_map={

                    "High": RED,

                    "Medium": ORANGE,

                    "Low": GREEN
                },

                labels={

                    "risk_percentage": "Predicted Risk (%)",

                    "order_id": "Order ID",

                    "risk_level": "Risk Level"
                }
            )

            fig.update_traces(

                texttemplate="%{text:.2f}%",

                textposition="outside"
            )

            fig.update_xaxes(

                range=[0, 110]
            )

            fig.update_yaxes(

                categoryorder="total ascending"
            )

            show_chart(

                style_chart(

                    fig,

                    height=max(380, limit * 36)
                )
            )

            st.dataframe(

                df.sort_values(

                    "risk_percentage",

                    ascending=False
                ),

                hide_index=True,

                use_container_width=True
            )

    with tab2:

        order_id = st.text_input(

            "Enter Pending Order ID",

            value="ORD09597"
        )

        if st.button(

            "Predict Delivery Risk",

            type="primary"
        ):

            if not order_id.strip():

                st.warning("Enter an order ID.")

            else:

                result = api.get_order_prediction(

                    order_id
                )

                percentage = result["risk_percentage"]

                level = result["risk_level"]

                color = {

                    "High": RED,

                    "Medium": ORANGE,

                    "Low": GREEN

                }.get(level, BLUE)

                fig = go.Figure(

                    go.Indicator(

                        mode="gauge+number",

                        value=percentage,

                        number={

                            "suffix": "%",

                            "valueformat": ".2f"
                        },

                        title={

                            "text": "Predicted Delivery Risk"
                        },

                        gauge={

                            "axis": {

                                "range": [0, 100]
                            },

                            "bar": {

                                "color": color
                            },

                            "steps": [

                                {

                                    "range": [0, 24],

                                    "color": "#123B32"
                                },

                                {

                                    "range": [24, 60],

                                    "color": "#493719"
                                },

                                {

                                    "range": [60, 100],

                                    "color": "#492431"
                                }
                            ]
                        }
                    )
                )

                show_chart(

                    style_chart(fig)
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(

                    "Risk Level",

                    level
                )

                col2.metric(

                    "Customer City",

                    result.get("customer_city", "N/A")
                )

                col3.metric(

                    "Delivery Partner",

                    result.get("delivery_partner", "N/A")
                )

                st.info(

                    result["recommended_action"]
                )

                st.caption(

                    "Risk scores are estimates based "
                    "on synthetic data."
                )


# ============================================================
# 10. AI ASSISTANT PAGE
# ============================================================

def chat_page():

    page_header(

        "AI Operations Assistant",

        "Ask business questions powered by "
        "Gemini and LangGraph."
    )

    col1, col2 = st.columns(2)

    with col1:

        if st.button(

            "Clear Conversation",

            use_container_width=True
        ):

            api.clear_memory()

            st.session_state.messages = []

            st.rerun()

    with col2:

        if st.button(

            "New Session",

            use_container_width=True
        ):

            api.reset_session()

            st.session_state.messages = []

            st.session_state.report = None

            st.session_state.draft = None

            st.session_state.pdf_bytes = None

            st.rerun()

    with st.expander("Example business questions"):

        st.write(

            "- Which delivery partner has the highest delay rate?"
        )

        st.write(

            "- Compare historical delays with predicted risk."
        )

        st.write(

            "- Find the worst performing city and "
            "show its top 5 risky orders."
        )

        st.write(

            "- Show me only the top 3 in that city."
        )

    for message in st.session_state.messages:

        with st.chat_message(

            message["role"]
        ):

            st.markdown(

                message["content"]
            )

    question = st.chat_input(

        "Ask AgentOps a business question..."
    )

    if question:

        st.session_state.messages.append({

            "role": "user",

            "content": question
        })

        with st.chat_message("user"):

            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner(

                "Analyzing business information..."
            ):

                try:

                    result = api.ask_agent(

                        question
                    )

                    answer = result["answer"]

                    st.markdown(answer)

                    st.caption(

                        f"Intent: {result['intent']} | "

                        f"Route: {result['route']}"
                    )

                    st.session_state.messages.append({

                        "role": "assistant",

                        "content": answer
                    })

                except api.APIError as error:

                    st.error(str(error))


# ============================================================
# 11. REPORTS PAGE
# ============================================================

def reports_page():

    page_header(

        "Business Reports",

        "Generate automated PDF reports containing "
        "business analytics and ML predictions."
    )

    st.info(

        "Each report includes five pages, six charts, "
        "priority orders and operational recommendations."
    )

    if st.button(

        "Generate Business Report",

        type="primary"
    ):

        with st.spinner(

            "Generating PDF report..."
        ):

            report = api.generate_report()

            st.session_state.report = report

            st.session_state.pdf_bytes = None

            st.session_state.draft = None

            st.session_state.pdf_bytes = (

                api.download_report(

                    report["report_id"]
                )
            )

            st.success(

                "PDF report generated successfully!"
            )

    report = st.session_state.report

    if report:

        col1, col2, col3 = st.columns(3)

        col1.metric(

            "Total Pages",

            report["total_pages"]
        )

        col2.metric(

            "Charts",

            report["total_charts"]
        )

        col3.metric(

            "File Size",

            f"{report['file_size_kb']:.2f} KB"
        )

        st.write("")

        st.write(

            "**Report name:**",

            report["report_name"]
        )

        if st.session_state.pdf_bytes:

            st.download_button(

                "Download PDF Report",

                data=st.session_state.pdf_bytes,

                file_name=report["report_name"],

                mime="application/pdf",

                type="primary"
            )

    section_heading("Session Report History")

    history = api.list_reports()

    if history["reports"]:

        df = pd.DataFrame(

            history["reports"]
        )

        st.dataframe(

            df[[

                "report_name",

                "generated_at",

                "file_size_kb"
            ]],

            hide_index=True,

            use_container_width=True
        )

    else:

        st.info("No reports generated in this session.")


# ============================================================
# 12. EMAIL AUTOMATION PAGE
# ============================================================

def email_page():

    page_header(

        "Email Automation",

        "Prepare management emails with PDF attachments "
        "and human approval."
    )

    st.warning(

        "Dry-run mode is active. "
        "No real emails will be sent."
    )

    report = st.session_state.report

    if not report:

        st.info(

            "Generate a PDF from the Reports page first."
        )

        return

    st.success(

        f"Selected report: {report['report_name']}"
    )

    recipient = st.text_input(

        "Recipient Email",

        placeholder="manager@example.com"
    )

    if st.button(

        "Prepare Email Preview",

        type="primary"
    ):

        if not recipient.strip():

            st.warning("Enter a recipient email.")

        else:

            st.session_state.draft = (

                api.prepare_email(

                    recipient.strip(),

                    report["report_id"]
                )
            )

    draft = st.session_state.draft

    if draft:

        section_heading("Email Preview")

        with st.container(border=True):

            st.write(

                "**From:**",

                draft["sender"]
            )

            st.write(

                "**To:**",

                draft["recipient"]
            )

            st.write(

                "**Subject:**",

                draft["subject"]
            )

            st.divider()

            st.text(

                draft["body"]
            )

            st.divider()

            st.write(

                "**Attachment:**",

                draft["attachment"]
            )

        if draft["status"] == "awaiting_approval":

            col1, col2 = st.columns(2)

            with col1:

                if st.button(

                    "Approve Email",

                    type="primary",

                    use_container_width=True
                ):

                    result = api.email_decision(

                        draft["draft_id"],

                        "approve"
                    )

                    st.session_state.draft.update(

                        result
                    )

                    st.rerun()

            with col2:

                if st.button(

                    "Reject Email",

                    use_container_width=True
                ):

                    result = api.email_decision(

                        draft["draft_id"],

                        "reject"
                    )

                    st.session_state.draft.update(

                        result
                    )

                    st.rerun()

        elif draft["status"] == "dry_run_approved":

            st.success(

                "Email approved successfully. "
                "Dry run completed."
            )

        elif draft["status"] == "cancelled":

            st.error(

                "Email rejected. No email was sent."
            )


# ============================================================
# 13. PAGE NAVIGATION
# ============================================================

PAGES = {

    "Overview": overview_page,

    "Business Analytics": analytics_page,

    "ML Predictions": predictions_page,

    "AI Assistant": chat_page,

    "Reports": reports_page,

    "Email Automation": email_page
}


try:

    PAGES[page]()

except api.APIError as error:

    st.error(str(error))

except Exception as error:

    st.error(

        f"Unable to load this page: "
        f"{type(error).__name__}"
    )

    with st.expander("Development error details"):

        st.exception(error)


# ============================================================
# 14. FOOTER
# ============================================================

st.divider()

st.caption(

    f"AgentOps | AI Business Operations Platform | "

    f"Rendered {datetime.now():%d %b %Y, %I:%M %p} | "

    "Synthetic dataset"
)