# ============================================================
# AGENTOPS - HUMAN APPROVAL AND RETRY WORKFLOW
# ============================================================

import os
import ssl
import smtplib

from getpass import getpass

from typing import TypedDict

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.types import (
    interrupt,
    RetryPolicy
)

from langgraph.checkpoint.memory import (
    InMemorySaver
)


# ============================================================
# 1. WORKFLOW STATE
# ============================================================

class ApprovalState(TypedDict, total=False):

    task: str

    live: bool

    recipient: str

    sender: str

    preview: str

    approved: bool

    status: str

    answer: str

    error: str

    risk_summary: dict


# ============================================================
# 2. RETRY POLICY
# ============================================================

def create_retry_policy(initial_interval=1.0):

    return RetryPolicy(

        max_attempts=3,

        initial_interval=initial_interval,

        backoff_factor=2.0,

        max_interval=8.0,

        jitter=False,

        retry_on=(
            TimeoutError,
            ConnectionError
        )
    )


# ============================================================
# 3. LOAD ML RISK INFORMATION
# ============================================================

def load_risk_summary():

    from tools.prediction_tool import (
        get_risk_summary
    )

    return get_risk_summary()


# ============================================================
# 4. GENERATE PDF AND EMAIL MESSAGE
# ============================================================

def prepare_email(sender, recipient):

    from tools.pdf_tool import (
        generate_pdf_report
    )

    from tools.email_tool import (
        build_message
    )

    report = generate_pdf_report()

    message = build_message(

        report,

        sender,

        recipient
    )

    attachment = next(
        message.iter_attachments()
    )

    preview = (

        f"From: {message['From']}\n"

        f"To: {message['To']}\n"

        f"Subject: {message['Subject']}\n\n"

        f"{message.get_body().get_content()}\n"

        f"Attachment: {attachment.get_filename()}\n"

        f"PDF location: {report['report_path']}\n"

        f"File size: {report['file_size_kb']} KB"
    )

    return message, preview


# ============================================================
# 5. LIVE EMAIL SUBMISSION
# ============================================================

def submit_email(message):

    host = os.getenv(
        "AGENTOPS_SMTP_HOST",
        ""
    )

    sender = os.getenv(
        "AGENTOPS_SMTP_USER",
        ""
    )

    if host != "smtp.gmail.com":

        raise ValueError(
            "Expected Gmail SMTP configuration."
        )

    if not sender:

        raise ValueError(
            "SMTP sender is missing."
        )

    if sender != str(message["From"]):

        raise ValueError(
            "Sender configuration changed after preview."
        )

    recipient = str(
        message["To"]
    )

    password = getpass(

        "Enter Gmail App Password "
        "(leave blank to cancel): "
    )

    if not password:

        return {

            "status": "cancelled",

            "answer": (
                "Email cancelled. "
                "No password was provided."
            )
        }

    try:

        with smtplib.SMTP_SSL(

            host,

            465,

            context=ssl.create_default_context(),

            timeout=30

        ) as smtp:

            smtp.login(

                sender,

                password
            )

            smtp.send_message(

                message,

                from_addr=sender,

                to_addrs=[recipient]
            )

        return {

            "status": "accepted_by_smtp",

            "answer": (

                "Email accepted by the SMTP server.\n"

                f"Recipient: {recipient}\n"

                "Check the recipient inbox to confirm delivery."
            )
        }

    except smtplib.SMTPAuthenticationError:

        return {

            "status": "authentication_failed",

            "answer": (

                "SMTP authentication failed. "
                "Check your Gmail App Password."
            )
        }

    except OSError:

        return {

            "status": "submission_unconfirmed",

            "answer": (

                "Email submission could not be confirmed. "

                "Check your Sent folder before retrying."
            )
        }


# ============================================================
# 6. HUMAN APPROVAL NODE
# ============================================================

def approval_node(state):

    decision = interrupt({

        "type": "email_approval",

        "recipient": state["recipient"],

        "preview": state["preview"],

        "live": state["live"],

        "message": "Human approval required."
    })

    # Only an explicit Boolean True is accepted

    approved = decision is True

    return {

        "approved": approved,

        "status": (

            "approved"

            if approved

            else "rejected"
        )
    }


# ============================================================
# 7. APPROVAL ROUTER
# ============================================================

def approval_destination(state):

    if state.get("approved") is True:

        return "submit_email"

    return "cancel_email"


# ============================================================
# 8. BUILD APPROVAL GRAPH
# ============================================================

def build_approval_graph(

    prepare_fn=prepare_email,

    submit_fn=submit_email,

    risk_fn=load_risk_summary,

    retry_interval=1.0

):

    graph = StateGraph(
        ApprovalState
    )

    checkpointer = InMemorySaver()

    # Keep prepared email objects outside checkpoint state.
    # Create a separate graph instance for each email operation.

    prepared_messages = {}

    # --------------------------------------------------------
    # NODE 1 - Prepare email
    # --------------------------------------------------------

    def prepare_node(state):

        try:

            sender = state["sender"]

            recipient = state["recipient"]

            message, preview = prepare_fn(

                sender,

                recipient
            )

            prepared_messages["message"] = message

            return {

                "preview": preview,

                "status": "awaiting_approval",

                "approved": False
            }

        except Exception as error:

            return {

                "status": "preparation_failed",

                "error": type(error).__name__,

                "answer": (

                    "Unable to prepare the email. "
                    "No email was sent."
                )
            }

    # --------------------------------------------------------
    # NODE 2 - Check preparation
    # --------------------------------------------------------

    def preparation_destination(state):

        if state["status"] == "preparation_failed":

            return END

        return "human_approval"

    # --------------------------------------------------------
    # NODE 3 - Submit approved email
    # --------------------------------------------------------

    def submit_node(state):

        if state.get("approved") is not True:

            return {

                "status": "rejected",

                "answer": "Human approval was not received."
            }

        # Consume the prepared message once

        message = prepared_messages.pop(
            "message",
            None
        )

        if message is None:

            return {

                "status": "missing_message",

                "answer": (

                    "The approved message is unavailable. "
                    "Prepare a new preview."
                )
            }

        if not state["live"]:

            return {

                "status": "dry_run_approved",

                "answer": (

                    "Human approval received.\n"

                    "Dry run completed successfully.\n"

                    "No real email was sent."
                )
            }

        try:

            return submit_fn(message)

        except Exception as error:

            return {

                "status": "submission_unconfirmed",

                "error": type(error).__name__,

                "answer": (

                    "Email submission status is uncertain. "

                    "Check your Sent folder before retrying."
                )
            }

    # --------------------------------------------------------
    # NODE 4 - Cancel email
    # --------------------------------------------------------

    def cancel_node(state):

        prepared_messages.pop(

            "message",

            None
        )

        return {

            "status": "cancelled",

            "answer": (

                "Email rejected by the user.\n"

                "No email was sent."
            )
        }

    # --------------------------------------------------------
    # NODE 5 - ML risk analysis
    # --------------------------------------------------------

    def risk_node(state):

        # Temporary exceptions must propagate to LangGraph
        # so that its retry policy can handle them.

        result = risk_fn()

        if not isinstance(result, dict):

            raise ValueError(
                "Invalid prediction response."
            )

        total = result["total_pending_orders"]

        high = result["high_risk_orders"]

        medium = result["medium_risk_orders"]

        low = result["low_risk_orders"]

        flagged = result["total_flagged_orders"]

        if high + medium + low != total:

            raise ValueError(
                "Inconsistent risk distribution."
            )

        if high + medium != flagged:

            raise ValueError(
                "Inconsistent flagged order count."
            )

        answer = (

            "ML RISK SUMMARY\n\n"

            f"Pending Orders: {total:,}\n"

            f"High Risk: {high:,}\n"

            f"Medium Risk: {medium:,}\n"

            f"Low Risk: {low:,}\n"

            f"Flagged Orders: {flagged:,}"
        )

        return {

            "risk_summary": result,

            "status": "success",

            "answer": answer
        }

    # --------------------------------------------------------
    # Register workflow nodes
    # --------------------------------------------------------

    graph.add_node(

        "prepare_email",

        prepare_node
    )

    graph.add_node(

        "human_approval",

        approval_node
    )

    graph.add_node(

        "submit_email",

        submit_node
    )

    graph.add_node(

        "cancel_email",

        cancel_node
    )

    graph.add_node(

        "risk_analysis",

        risk_node,

        retry_policy=create_retry_policy(
            retry_interval
        )
    )

    # --------------------------------------------------------
    # Define entry routes
    # --------------------------------------------------------

    graph.add_conditional_edges(

        START,

        lambda state: state["task"],

        {

            "email": "prepare_email",

            "risk": "risk_analysis"
        }
    )

    # --------------------------------------------------------
    # Email workflow
    # --------------------------------------------------------

    graph.add_conditional_edges(

        "prepare_email",

        preparation_destination,

        [

            "human_approval",

            END
        ]
    )

    graph.add_conditional_edges(

        "human_approval",

        approval_destination,

        [

            "submit_email",

            "cancel_email"
        ]
    )

    # --------------------------------------------------------
    # Ending points
    # --------------------------------------------------------

    graph.add_edge(

        "submit_email",

        END
    )

    graph.add_edge(

        "cancel_email",

        END
    )

    graph.add_edge(

        "risk_analysis",

        END
    )

    return graph.compile(

        checkpointer=checkpointer
    )