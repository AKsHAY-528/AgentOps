# ============================================================
# AGENTOPS - UNIFIED AI APPLICATION
# ============================================================

import os

from langgraph.types import Command

from agents.graph import (

    build_memory_graph,

    create_session_config
)

from agents.approval_graph import (
    build_approval_graph
)


# ============================================================
# 1. DISPLAY APPLICATION HEADER
# ============================================================

def display_header():

    print("=" * 70)

    print("AGENTOPS - INTELLIGENT BUSINESS OPERATIONS PLATFORM")

    print("=" * 70)

    print("\nFeatures Enabled:")

    print("[OK] Intelligent intent routing")

    print("[OK] SQL business analytics")

    print("[OK] Machine learning predictions")

    print("[OK] Multi-step tool execution")

    print("[OK] Conversation memory")

    print("[OK] PDF report generation")

    print("[OK] Human approval workflow")

    print("[OK] Automatic retries for risk analysis")

    print("\nAvailable Commands:")

    print("/compare     - Compare SQL and ML results")

    print("/memory      - Display conversation memory")

    print("/reset       - Clear conversation context")

    print("/new         - Start a new conversation")

    print("/risk        - Risk analysis with retry policy")

    print("/email       - Email approval simulation")

    print("/email-live  - Real email with approval")

    print("/help        - Display available commands")

    print("exit         - Close application")


# ============================================================
# 2. EXECUTE EMAIL APPROVAL WORKFLOW
# ============================================================

def execute_email_workflow(live=False):

    from tools.email_tool import address

    print("\n" + "=" * 65)

    print("AGENTOPS - HUMAN APPROVAL WORKFLOW")

    print("=" * 65)

    if live:

        print("\nMODE: LIVE EMAIL DELIVERY")

        sender = os.getenv(

            "AGENTOPS_SMTP_USER",

            ""
        )

        host = os.getenv(

            "AGENTOPS_SMTP_HOST",

            ""
        )

        if not sender or host != "smtp.gmail.com":

            print(

                "\nGmail SMTP configuration is missing "
                "or invalid."
            )

            return

    else:

        print("\nMODE: DRY RUN")

        sender = "demo@example.com"

    recipient = input(

        "\nEnter recipient email "
        "(blank to cancel): "

    ).strip()

    if not recipient:

        print("Email preparation cancelled.")

        return

    try:

        address(recipient)

        address(sender)

    except ValueError:

        print("Invalid email address.")

        return

    # Create isolated email workflow

    approval_app = build_approval_graph()

    approval_config = create_session_config()

    print("\nPreparing email and PDF report...")

    result = approval_app.invoke(

        {

            "task": "email",

            "live": live,

            "sender": sender,

            "recipient": recipient
        },

        config=approval_config
    )

    # Check whether LangGraph paused

    interrupts = result.get(

        "__interrupt__",

        ()
    )

    if not interrupts:

        print(

            result.get(

                "answer",

                "Unable to prepare approval request."
            )
        )

        return

    approval_request = interrupts[0].value

    print("\n" + "=" * 65)

    print("WORKFLOW PAUSED - HUMAN APPROVAL REQUIRED")

    print("=" * 65)

    print(

        "\n",

        approval_request["preview"]
    )

    # --------------------------------------------------------
    # Explicit human confirmation
    # --------------------------------------------------------

    if live:

        expected_confirmation = (

            f"SEND {recipient}"
        )

    else:

        expected_confirmation = "APPROVE"

    print("\n" + "-" * 65)

    print(

        f"Type {expected_confirmation} to approve."
    )

    print("Any other input cancels the operation.")

    decision = input(

        "\nYour decision: "
    )

    approved = (

        decision == expected_confirmation
    )

    print("\nResuming LangGraph workflow...")

    # Resume the same checkpointed workflow

    final_result = approval_app.invoke(

        Command(

            resume=approved
        ),

        config=approval_config
    )

    print("\n" + "=" * 65)

    print("FINAL WORKFLOW STATUS")

    print("=" * 65)

    print(

        "Status:",

        final_result.get("status")
    )

    print(

        "\nAgentOps:",

        final_result.get("answer")
    )


# ============================================================
# 3. EXECUTE RISK ANALYSIS WITH RETRIES
# ============================================================

def execute_risk_workflow():

    print("\nExecuting risk analysis...")

    risk_app = build_approval_graph()

    risk_config = create_session_config()

    try:

        result = risk_app.invoke(

            {

                "task": "risk"
            },

            config=risk_config
        )

        print("\nAgentOps:\n")

        print(

            result["answer"]
        )

    except (TimeoutError, ConnectionError):

        print(

            "\nRisk analysis failed after "
            "three attempts."
        )

    except ValueError:

        print(

            "\nInvalid risk data received. "
            "Check the prediction pipeline."
        )

    except Exception as error:

        print(

            f"\nRisk analysis error: "
            f"{type(error).__name__}"
        )


# ============================================================
# 4. EXECUTE EXISTING MEMORY WORKFLOW
# ============================================================

def execute_business_workflow(

    app,

    config,

    question

):

    print("\n" + "-" * 65)

    print("WORKFLOW EXECUTION")

    print("-" * 65)

    for update in app.stream(

        {

            "question": question
        },

        config=config,

        stream_mode="updates"
    ):

        for node, fields in update.items():

            print(

                f"\n[COMPLETED] {node}"
            )

            if not fields:

                continue

            if node == "memory_router":

                print(

                    "[INTENT]",

                    fields.get("intent")
                )

                print(

                    "[ROUTE]",

                    fields.get("route")
                )

                print(

                    "[METHOD]",

                    fields.get("routing_method")
                )

            if fields.get("answer"):

                print("\nAgentOps:\n")

                print(

                    fields["answer"]
                )


# ============================================================
# 5. MAIN APPLICATION
# ============================================================

def main():

    app = build_memory_graph()

    config = create_session_config()

    display_header()

    print(

        "\nSession ID:",

        config["configurable"]["thread_id"]
    )

    while True:

        try:

            question = input(

                "\nYou: "

            ).strip()

            if not question:

                continue

            command = question.casefold()

            # Exit application

            if command in {

                "exit",

                "quit"
            }:

                print(

                    "\nAgentOps session ended."
                )

                break

            # Display help

            if command == "/help":

                display_header()

                continue

            # Create new session

            if command == "/new":

                config = create_session_config()

                print(

                    "\nNew conversation started."
                )

                print(

                    "Session ID:",

                    config["configurable"]["thread_id"]
                )

                continue

            # Email simulation

            if command == "/email":

                execute_email_workflow(

                    live=False
                )

                continue

            # Live email workflow

            if command == "/email-live":

                execute_email_workflow(

                    live=True
                )

                continue

            # Risk analysis with retries

            if command == "/risk":

                execute_risk_workflow()

                continue

            # Existing intelligent workflow

            execute_business_workflow(

                app,

                config,

                question
            )

        except (KeyboardInterrupt, EOFError):

            print(

                "\nSession stopped. "
                "If email submission was in progress, "
                "check your Sent folder."
            )

            break

        except Exception as error:

            print(

                f"\n[APPLICATION ERROR] "
                f"{type(error).__name__}"
            )

            print(

                "The request could not be completed."
            )


# ============================================================
# 6. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()