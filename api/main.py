# ============================================================
# AGENTOPS - FASTAPI BACKEND
# ============================================================

from fastapi import FastAPI

from api.schemas import HealthResponse

from api.routes.analytics import (
    router as analytics_router
)

from api.routes.predictions import (
    router as predictions_router
)

from api.routes.chat import (
    router as chat_router
)

from api.routes.reports import (
    router as reports_router
)

from api.routes.email import (
    router as email_router
)


# ============================================================
# 1. APPLICATION INFORMATION
# ============================================================

APP_NAME = "AgentOps"

APP_VERSION = "1.1.0"


# ============================================================
# 2. INITIALIZE FASTAPI
# ============================================================

app = FastAPI(

    title="AgentOps - AI Business Operations Platform",

    description="""

    AgentOps is an AI-powered business operations
    platform combining machine learning, SQL analytics,
    intelligent agents and automated reporting.

    Features:

    - Historical business analytics
    - Machine learning predictions
    - Gemini-powered AI assistant
    - LangGraph workflow orchestration
    - Conversation memory
    - Automated PDF reporting
    - Email drafting
    - Human approval workflows

    Create a conversation session using POST /chat/session.

    Enter the returned session token using the
    Swagger Authorize button.

    Email approval currently operates in dry-run mode.

    """,

    version=APP_VERSION,

    docs_url="/docs",

    redoc_url="/redoc"
)


# ============================================================
# 3. ROOT ENDPOINT
# ============================================================

@app.get(

    "/",

    tags=["System"],

    summary="Get application information"
)

def home():

    return {

        "application": APP_NAME,

        "version": APP_VERSION,

        "message": "AgentOps API is running successfully.",

        "documentation": "/docs",

        "health_check": "/health",

        "features": [

            "Business Analytics",

            "Machine Learning Predictions",

            "AI Agent",

            "Conversation Memory",

            "PDF Reporting",

            "Email Approval"
        ]
    }


# ============================================================
# 4. HEALTH CHECK
# ============================================================

@app.get(

    "/health",

    response_model=HealthResponse,

    tags=["System"],

    summary="Check API server health"
)

def health_check():

    return {

        "status": "healthy",

        "application": APP_NAME,

        "version": APP_VERSION
    }


# ============================================================
# 5. REGISTER API ROUTERS
# ============================================================

app.include_router(
    analytics_router
)

app.include_router(
    predictions_router
)

app.include_router(
    chat_router
)

app.include_router(
    reports_router
)

app.include_router(
    email_router
)