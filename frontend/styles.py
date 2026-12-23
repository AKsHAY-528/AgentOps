# ============================================================
# AGENTOPS - DASHBOARD STYLING
# ============================================================

import streamlit as st


def apply_styles():

    st.markdown(
        """
        <style>

        .stApp {
            background-color: #090F1C;
        }

        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 2rem;
            max-width: 1600px;
        }

        [data-testid="stSidebar"] {
            background-color: #0D1525;
            border-right: 1px solid #1E293B;
        }

        [data-testid="stMetric"] {
            background: #111B2E;
            border: 1px solid #25334A;
            border-radius: 14px;
            padding: 20px;
            min-height: 128px;
            transition: all 0.2s ease;
        }

        [data-testid="stMetric"]:hover {
            border-color: #3B82F6;
            transform: translateY(-3px);
        }

        [data-testid="stMetricValue"] {
            font-size: 30px;
            font-weight: 700;
            color: #F8FAFC;
        }

        [data-testid="stMetricLabel"] {
            color: #94A3B8;
            font-size: 14px;
        }

        [data-testid="stPlotlyChart"] {
            background: #111B2E;
            border-radius: 14px;
            border: 1px solid #25334A;
            overflow: hidden;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid #25334A;
            border-radius: 12px;
            overflow: hidden;
        }

        .brand {
            font-size: 29px;
            font-weight: 800;
            color: #F8FAFC;
            letter-spacing: -1px;
        }

        .brand-accent {
            color: #3B82F6;
        }

        .brand-subtitle {
            font-size: 12px;
            color: #94A3B8;
            margin-top: 4px;
            letter-spacing: 0.8px;
        }

        .page-title {
            font-size: 32px;
            font-weight: 750;
            color: #F8FAFC;
            margin-bottom: 3px;
        }

        .page-subtitle {
            color: #94A3B8;
            font-size: 15px;
            margin-bottom: 25px;
        }

        .section-heading {
            font-size: 20px;
            font-weight: 650;
            color: #F1F5F9;
            margin-top: 20px;
            margin-bottom: 12px;
        }

        .insight-box {
            padding: 20px;
            border-radius: 12px;
            background: #112441;
            border-left: 4px solid #3B82F6;
            color: #DCEAFE;
            margin-top: 18px;
            margin-bottom: 12px;
            line-height: 1.7;
        }

        .stButton > button {
            border-radius: 9px;
            font-weight: 600;
            min-height: 42px;
        }

        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 14px;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


def page_header(title, subtitle):

    from html import escape

    st.markdown(

        f"""
        <div class="page-title">
            {escape(title)}
        </div>

        <div class="page-subtitle">
            {escape(subtitle)}
        </div>
        """,

        unsafe_allow_html=True
    )


def section_heading(title):

    from html import escape

    st.markdown(

        f"""
        <div class="section-heading">
            {escape(title)}
        </div>
        """,

        unsafe_allow_html=True
    )


def insight_box(message):

    from html import escape

    st.markdown(

        f"""
        <div class="insight-box">
            <strong>Business Insight</strong><br>
            {escape(message)}
        </div>
        """,

        unsafe_allow_html=True
    )