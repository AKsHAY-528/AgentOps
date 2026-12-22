# ============================================================
# AGENTOPS - PDF REPORT APIs
# ============================================================

import logging

from pathlib import Path

from threading import Lock

from uuid import uuid4

from fastapi import (

    APIRouter,

    Depends,

    HTTPException
)

from fastapi.responses import FileResponse

from api.session_manager import (

    AgentSession,

    get_session
)

from tools.pdf_tool import generate_pdf_report

from tools.report_tool import PDF_DIR


# ============================================================
# 1. CONFIGURATION
# ============================================================

logger = logging.getLogger(__name__)

router = APIRouter(

    prefix="/reports",

    tags=["PDF Reports"]
)


# Existing chart generation uses shared output filenames

REPORT_GENERATION_LOCK = Lock()


# ============================================================
# 2. VALIDATE PDF LOCATION
# ============================================================

def validate_pdf_path(report):

    try:

        report_path = Path(

            report["report_path"]

        ).resolve(strict=True)

    except (OSError, KeyError):

        raise HTTPException(

            status_code=404,

            detail="Report file not found."
        )

    if (

        report_path.parent != Path(PDF_DIR).resolve()

        or report_path.suffix.lower() != ".pdf"

        or report_path.name != report["report_name"]

        or not report_path.is_file()

    ):

        raise HTTPException(

            status_code=403,

            detail="Invalid report location."
        )

    return report_path


# ============================================================
# 3. GENERATE PDF REPORT
# ============================================================

@router.post(

    "/generate",

    status_code=201,

    summary="Generate a complete business PDF report"
)

def create_report(

    session: AgentSession = Depends(
        get_session
    )
):

    try:

        with REPORT_GENERATION_LOCK:

            report = generate_pdf_report()

        if report.get("status") != "success":

            raise HTTPException(

                status_code=500,

                detail="Report generation failed."
            )

        validate_pdf_path(report)

        report_id = str(uuid4())

        with session.lock:

            session.reports[report_id] = report

        return {

            "status": "success",

            "report_id": report_id,

            "report_name": report["report_name"],

            "total_pages": report["total_pages"],

            "total_charts": report["total_charts"],

            "file_size_kb": report["file_size_kb"],

            "generated_at": report["generated_at"],

            "download_url":
                f"/reports/{report_id}/download"
        }

    except HTTPException:

        raise

    except Exception as error:

        logger.exception(
            "PDF generation failed."
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to generate PDF report."

        ) from error


# ============================================================
# 4. LIST SESSION REPORTS
# ============================================================

@router.get(

    "/",

    summary="List reports generated in this session"
)

def list_reports(

    session: AgentSession = Depends(
        get_session
    )
):

    with session.lock:

        reports = [

            {

                "report_id": report_id,

                "report_name": report["report_name"],

                "generated_at": report["generated_at"],

                "file_size_kb": report["file_size_kb"],

                "download_url":
                    f"/reports/{report_id}/download"
            }

            for report_id, report

            in session.reports.items()
        ]

    return {

        "total_reports": len(reports),

        "reports": reports
    }


# ============================================================
# 5. DOWNLOAD PDF REPORT
# ============================================================

@router.get(

    "/{report_id}/download",

    response_class=FileResponse,

    summary="Download a generated PDF report"
)

def download_report(

    report_id: str,

    session: AgentSession = Depends(
        get_session
    )
):

    with session.lock:

        report = session.reports.get(
            report_id
        )

    if report is None:

        raise HTTPException(

            status_code=404,

            detail="Report not found in this session."
        )

    report_path = validate_pdf_path(
        report
    )

    return FileResponse(

        path=report_path,

        filename=report["report_name"],

        media_type="application/pdf"
    )