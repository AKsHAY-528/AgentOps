# ============================================================
# AGENTOPS - FRONTEND API CLIENT
# ============================================================

import os

import requests

import streamlit as st


# ============================================================
# 1. BACKEND CONFIGURATION
# ============================================================

API_BASE_URL = os.getenv(

    "AGENTOPS_API_URL",

    "http://127.0.0.1:8000"

).rstrip("/")


# ============================================================
# 2. CUSTOM API ERROR
# ============================================================

class APIError(Exception):

    pass


# ============================================================
# 3. GENERIC API REQUEST
# ============================================================

def api_request(

    method,

    endpoint,

    params=None,

    data=None,

    protected=False,

    binary=False,

    timeout=60

):

    headers = {}

    if protected:

        token = get_session_token()

        headers["X-Session-Token"] = token

    try:

        response = requests.request(

            method=method,

            url=f"{API_BASE_URL}{endpoint}",

            params=params,

            json=data,

            headers=headers,

            timeout=timeout
        )

    except requests.exceptions.ConnectionError:

        raise APIError(

            "Backend is unavailable. "
            "Please start the FastAPI server."
        )

    except requests.exceptions.Timeout:

        raise APIError(

            "The backend request timed out."
        )

    except requests.exceptions.RequestException:

        raise APIError(

            "Unable to connect to the backend."
        )

    if response.status_code == 401:

        st.session_state.pop(

            "api_token",

            None
        )

        raise APIError(

            "Session expired. Please retry your request."
        )

    if not response.ok:

        try:

            detail = response.json().get(

                "detail",

                "Request failed."
            )

        except ValueError:

            detail = "Invalid server response."

        raise APIError(

            f"HTTP {response.status_code}: {detail}"
        )

    if binary:

        return response.content

    try:

        return response.json()

    except ValueError:

        raise APIError(

            "Backend returned invalid JSON."
        )


# ============================================================
# 4. SESSION MANAGEMENT
# ============================================================

def get_session_token():

    if "api_token" not in st.session_state:

        result = api_request(

            "POST",

            "/chat/session"
        )

        st.session_state.api_token = (

            result["session_token"]
        )

    return st.session_state.api_token


def reset_session():

    if "api_token" in st.session_state:

        try:

            api_request(

                "DELETE",

                "/chat/session",

                protected=True
            )

        except APIError:

            pass

    st.session_state.pop(

        "api_token",

        None
    )


# ============================================================
# 5. HEALTH CHECK
# ============================================================

def check_health():

    try:

        result = api_request(

            "GET",

            "/health",

            timeout=5
        )

        return result.get("status") == "healthy"

    except APIError:

        return False


# ============================================================
# 6. DATABASE ANALYTICS
# ============================================================

@st.cache_data(ttl=60, show_spinner=False)
def get_overall():

    return api_request(

        "GET",

        "/analytics/overall"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_cities():

    return api_request(

        "GET",

        "/analytics/cities"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_partners():

    return api_request(

        "GET",

        "/analytics/partners"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_weather():

    return api_request(

        "GET",

        "/analytics/weather"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_warehouse():

    return api_request(

        "GET",

        "/analytics/warehouse"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_delayed_value():

    return api_request(

        "GET",

        "/analytics/delayed-value"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_pending():

    return api_request(

        "GET",

        "/analytics/pending"
    )


# ============================================================
# 7. ML PREDICTIONS
# ============================================================

@st.cache_data(ttl=60, show_spinner=False)
def get_risk_summary():

    return api_request(

        "GET",

        "/predictions/summary"
    )


@st.cache_data(ttl=60, show_spinner=False)
def get_top_orders(limit=5, city=None):

    params = {

        "limit": limit
    }

    if city:

        params["city"] = city

    return api_request(

        "GET",

        "/predictions/top",

        params=params
    )


def get_order_prediction(order_id):

    from urllib.parse import quote

    order_id = quote(

        order_id.strip().upper(),

        safe=""
    )

    return api_request(

        "GET",

        f"/predictions/order/{order_id}"
    )


def get_city_prediction(city):

    from urllib.parse import quote

    city = quote(

        city.strip(),

        safe=""
    )

    return api_request(

        "GET",

        f"/predictions/city/{city}"
    )


# ============================================================
# 8. AI CHAT
# ============================================================

def ask_agent(question):

    return api_request(

        "POST",

        "/chat/ask",

        data={

            "question": question
        },

        protected=True,

        timeout=120
    )


def get_memory():

    return api_request(

        "GET",

        "/chat/memory",

        protected=True
    )


def clear_memory():

    return api_request(

        "DELETE",

        "/chat/memory",

        protected=True
    )


# ============================================================
# 9. REPORT GENERATION
# ============================================================

def generate_report():

    return api_request(

        "POST",

        "/reports/generate",

        protected=True,

        timeout=180
    )


def list_reports():

    return api_request(

        "GET",

        "/reports/",

        protected=True
    )


def download_report(report_id):

    return api_request(

        "GET",

        f"/reports/{report_id}/download",

        protected=True,

        binary=True,

        timeout=120
    )


# ============================================================
# 10. EMAIL APPROVAL
# ============================================================

def prepare_email(recipient, report_id):

    return api_request(

        "POST",

        "/email/preview",

        data={

            "recipient": recipient,

            "report_id": report_id
        },

        protected=True
    )


def email_decision(draft_id, decision):

    return api_request(

        "POST",

        f"/email/{draft_id}/decision",

        data={

            "decision": decision
        },

        protected=True
    )