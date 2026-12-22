# ============================================================
# AGENTOPS - EMAIL APPROVAL APIs
# ============================================================

import logging

from uuid import uuid4

from datetime import datetime, timezone

from typing import Literal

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

    get_session
)

from api.routes.reports import validate_pdf_path

from tools.email_tool import (

    address,

    build_message
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

logger = logging.getLogger(__name__)

router = APIRouter(

    prefix="/email",

    tags=["Email and Human Approval"]
)


# ============================================================
# 2. REQUEST SCHEMAS
# ============================================================

class EmailPreviewRequest(BaseModel):

    recipient: str = Field(

        min_length=5,

        max_length=254
    )

    report_id: str = Field(

        min_length=1,

        max_length=100
    )


class EmailDecisionRequest(BaseModel):

    decision: Literal[

        "approve",

        "reject"
    ]


# ============================================================
# 3. FORMAT EMAIL PREVIEW
# ============================================================

def format_preview(draft_id, draft):

    message = draft["message"]

    attachment = next(

        message.iter_attachments()
    )

    return {

        "draft_id": draft_id,

        "status": draft["status"],

        "mode": "dry_run",

        "sender": str(message["From"]),

        "recipient": str(message["To"]),

        "subject": str(message["Subject"]),

        "body": message.get_body().get_content(),

        "attachment": attachment.get_filename(),

        "created_at": draft["created_at"],

        "sent": False
    }


# ============================================================
# 4. CREATE EMAIL PREVIEW
# ============================================================

@router.post(

    "/preview",

    status_code=201,

    summary="Prepare an email with a PDF attachment"
)

def create_email_preview(

    request: EmailPreviewRequest,

    session: AgentSession = Depends(
        get_session
    )
):

    try:

        recipient = address(

            request.recipient.strip()
        )

    except ValueError:

        raise HTTPException(

            status_code=422,

            detail="Invalid recipient email address."
        )

    with session.lock:

        report = session.reports.get(

            request.report_id
        )

        if report is None:

            raise HTTPException(

                status_code=404,

                detail="Report not found in this session."
            )

        validate_pdf_path(report)

        try:

            message = build_message(

                report,

                "demo@example.com",

                recipient
            )

        except Exception as error:

            logger.exception(
                "Email preparation failed."
            )

            raise HTTPException(

                status_code=500,

                detail="Unable to prepare the email."

            ) from error

        draft_id = str(uuid4())

        draft = {

            "message": message,

            "status": "awaiting_approval",

            "created_at": datetime.now(

                timezone.utc

            ).isoformat()
        }

        session.drafts[draft_id] = draft

        return format_preview(

            draft_id,

            draft
        )


# ============================================================
# 5. RETRIEVE EMAIL DRAFT
# ============================================================

@router.get(

    "/{draft_id}",

    summary="Retrieve an email preview"
)

def get_email_preview(

    draft_id: str,

    session: AgentSession = Depends(
        get_session
    )
):

    with session.lock:

        draft = session.drafts.get(
            draft_id
        )

        if draft is None:

            raise HTTPException(

                status_code=404,

                detail="Email draft not found."
            )

        return format_preview(

            draft_id,

            draft
        )


# ============================================================
# 6. HUMAN APPROVAL OR REJECTION
# ============================================================

@router.post(

    "/{draft_id}/decision",

    summary="Approve or reject an email draft"
)

def email_decision(

    draft_id: str,

    request: EmailDecisionRequest,

    session: AgentSession = Depends(
        get_session
    )
):

    with session.lock:

        draft = session.drafts.get(
            draft_id
        )

        if draft is None:

            raise HTTPException(

                status_code=404,

                detail="Email draft not found."
            )

        # Prevent duplicate approvals

        if draft["status"] != "awaiting_approval":

            raise HTTPException(

                status_code=409,

                detail="This draft has already been processed."
            )

        if request.decision == "reject":

            draft["status"] = "cancelled"

            return {

                "draft_id": draft_id,

                "status": "cancelled",

                "message": "Email rejected by the user.",

                "sent": False
            }

        draft["status"] = "dry_run_approved"

        return {

            "draft_id": draft_id,

            "status": "dry_run_approved",

            "message": (

                "Human approval received. "

                "Dry run completed successfully."
            ),

            "sent": False
        }