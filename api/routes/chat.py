# ============================================================
# AGENTOPS - AI CHAT APIs
# ============================================================

import logging

from fastapi import (

    APIRouter,

    Depends,

    HTTPException
)

from pydantic import (

    BaseModel,

    Field
)

from api.session_manager import (

    AgentSession,

    create_session,

    get_session,

    delete_session,

    session_header,

    SESSION_TIMEOUT_SECONDS
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

logger = logging.getLogger(__name__)

router = APIRouter(

    prefix="/chat",

    tags=["AI Agent and Memory"]
)


# ============================================================
# 2. REQUEST SCHEMA
# ============================================================

class ChatRequest(BaseModel):

    question: str = Field(

        min_length=1,

        max_length=2000
    )


# ============================================================
# 3. RESPONSE SCHEMA
# ============================================================

class ChatResponse(BaseModel):

    question: str

    answer: str

    intent: str

    route: str


# ============================================================
# 4. CREATE CONVERSATION SESSION
# ============================================================

@router.post(

    "/session",

    status_code=201,

    summary="Create a new conversation session"
)

def start_session():

    token = create_session()

    return {

        "message": "Session created successfully.",

        "session_token": token,

        "expires_after_inactivity_seconds":
            SESSION_TIMEOUT_SECONDS
    }


# ============================================================
# 5. ASK BUSINESS QUESTION
# ============================================================

@router.post(

    "/ask",

    response_model=ChatResponse,

    summary="Ask AgentOps a business question"
)

def ask_question(

    request: ChatRequest,

    session: AgentSession = Depends(
        get_session
    )
):

    question = request.question.strip()

    if not question:

        raise HTTPException(

            status_code=422,

            detail="Question cannot be empty."
        )

    try:

        with session.lock:

            result = session.graph.invoke(

                {

                    "question": question
                },

                config=session.config
            )

        return {

            "question": question,

            "answer": result.get(

                "answer",

                "No response generated."
            ),

            "intent": result.get(

                "intent",

                "unknown"
            ),

            "route": result.get(

                "route",

                "unknown"
            )
        }

    except Exception as error:

        logger.exception(
            "AI workflow failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to process the question."

        ) from error


# ============================================================
# 6. VIEW CONVERSATION MEMORY
# ============================================================

@router.get(

    "/memory",

    summary="View current conversation memory"
)

def conversation_memory(

    session: AgentSession = Depends(
        get_session
    )
):

    with session.lock:

        snapshot = session.graph.get_state(

            session.config
        )

        state = snapshot.values or {}

        history = state.get(

            "conversation_history",

            []
        )

        return {

            "selected_city": state.get(

                "selected_city"
            ),

            "selected_city_delay": state.get(

                "selected_city_delay"
            ),

            "total_conversations": len(history),

            "conversation_history": history
        }


# ============================================================
# 7. CLEAR CONVERSATION MEMORY
# ============================================================

@router.delete(

    "/memory",

    summary="Clear conversation context"
)

def clear_memory(

    session: AgentSession = Depends(
        get_session
    )
):

    with session.lock:

        session.graph.invoke(

            {

                "question": "/reset"
            },

            config=session.config
        )

    return {

        "message": "Conversation context cleared."
    }


# ============================================================
# 8. END CONVERSATION SESSION
# ============================================================

@router.delete(

    "/session",

    summary="End the current session"
)

def end_session(

    token: str | None = Depends(
        session_header
    )
):

    if not token:

        raise HTTPException(

            status_code=401,

            detail="Session token is required."
        )

    delete_session(token)

    return {

        "message": "Session closed successfully."
    }