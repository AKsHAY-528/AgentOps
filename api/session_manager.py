# ============================================================
# AGENTOPS - API SESSION MANAGER
# ============================================================

from dataclasses import dataclass, field

from datetime import datetime, timezone

from secrets import token_urlsafe

from threading import RLock

from typing import Any

from fastapi import (
    Depends,
    HTTPException
)

from fastapi.security import APIKeyHeader

from agents.graph import (
    build_memory_graph,
    create_session_config
)

from agents.base_graph import build_graph

from agents.api_agent import run_api_agent


# ============================================================
# 1. SESSION HEADER
# ============================================================

session_header = APIKeyHeader(

    name="X-Session-Token",

    auto_error=False
)


# ============================================================
# 2. SESSION CONFIGURATION
# ============================================================

SESSION_TIMEOUT_SECONDS = 3600

SESSION_LIMIT = 100


# ============================================================
# 3. SESSION DATA STRUCTURE
# ============================================================

@dataclass
class AgentSession:

    graph: Any

    config: dict

    created_at: datetime

    last_activity: datetime

    reports: dict = field(
        default_factory=dict
    )

    drafts: dict = field(
        default_factory=dict
    )

    lock: Any = field(
        default_factory=RLock
    )


# ============================================================
# 4. IN-MEMORY SESSION STORAGE
# ============================================================

SESSIONS = {}

SESSION_LOCK = RLock()


# ============================================================
# 5. REMOVE EXPIRED SESSIONS
# ============================================================

def cleanup_expired_sessions():

    current_time = datetime.now(
        timezone.utc
    )

    with SESSION_LOCK:

        expired_tokens = [

            token

            for token, session in SESSIONS.items()

            if (

                current_time - session.last_activity

            ).total_seconds() > SESSION_TIMEOUT_SECONDS
        ]

        for token in expired_tokens:

            SESSIONS.pop(
                token,
                None
            )


# ============================================================
# 6. CREATE NEW SESSION
# ============================================================

def create_session():

    cleanup_expired_sessions()

    with SESSION_LOCK:

        if len(SESSIONS) >= SESSION_LIMIT:

            raise HTTPException(

                status_code=503,

                detail="Session capacity reached."
            )

        token = token_urlsafe(32)

        # Existing LangGraph workflow with API-compatible agent

        base_app = build_graph(

            agent=run_api_agent
        )

        memory_app = build_memory_graph(

            base_app=base_app
        )

        current_time = datetime.now(
            timezone.utc
        )

        session = AgentSession(

            graph=memory_app,

            config=create_session_config(),

            created_at=current_time,

            last_activity=current_time
        )

        SESSIONS[token] = session

        return token


# ============================================================
# 7. GET ACTIVE SESSION
# ============================================================

def get_session(

    token: str | None = Depends(
        session_header
    )
):

    cleanup_expired_sessions()

    if not token:

        raise HTTPException(

            status_code=401,

            detail="Session token is required."
        )

    with SESSION_LOCK:

        session = SESSIONS.get(
            token
        )

        if session is None:

            raise HTTPException(

                status_code=401,

                detail="Invalid or expired session."
            )

        session.last_activity = datetime.now(
            timezone.utc
        )

        return session


# ============================================================
# 8. DELETE SESSION
# ============================================================

def delete_session(token):

    with SESSION_LOCK:

        session = SESSIONS.pop(
            token,
            None
        )

    if session is None:

        raise HTTPException(

            status_code=401,

            detail="Invalid session."
        )

    return True