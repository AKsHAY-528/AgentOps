"""Review an AgentOps report email locally. Only the standalone CLI supports live SMTP."""
import argparse
import os
import re
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from getpass import getpass
from pathlib import Path

from tools.pdf_tool import generate_pdf_report
from tools.report_tool import PDF_DIR


def address(value):
    """Accept one plain ASCII address for this demonstration."""
    if not re.fullmatch(r"[A-Za-z0-9_+%-]+(?:\.[A-Za-z0-9_+%-]+)*@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", value):
        raise ValueError("Enter one plain email address without a display name.")
    return value


def build_message(report, sender, recipient):
    if report.get("status") != "success":
        raise ValueError("Report generation failed.")
    path = Path(report["report_path"]).resolve(strict=True)
    if (path.parent != Path(PDF_DIR).resolve() or path.name != report["report_name"]
            or not re.fullmatch(r"AgentOps_Report_[0-9_]+\.pdf", path.name)):
        raise ValueError("Expected a generated AgentOps PDF.")
    data = path.read_bytes()
    if not data.startswith(b"%PDF-") or not data.rstrip().endswith(b"%%EOF"):
        raise ValueError("Missing PDF header or trailer.")

    msg = EmailMessage()
    msg["From"] = address(sender)
    msg["To"] = address(recipient)
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=sender.split("@")[1])
    msg["Subject"] = f"AgentOps delivery review | {report['generated_at'][:10]}"
    msg.set_content(
        "Hello team,\n\n"
        f"Attached is the {report['total_pages']}-page AgentOps report with "
        f"{report['total_charts']} charts covering delivery performance and pending orders.\n\n"
        "Please review the priority orders on the last page and identify any "
        "shipments that need follow-up. The risk scores are estimates based on "
        "synthetic data.\n\nRegards,\nAgentOps"
    )
    msg.add_attachment(data, maintype="application", subtype="pdf", filename=path.name)
    return msg


def review_report(report, *, live=False):
    """Keep recipient, confirmation, credentials and PDF bytes outside Gemini."""
    mode = "LIVE" if live else "DRY RUN"
    print(f"\n[EMAIL | {mode}]")
    sender = os.getenv("AGENTOPS_SMTP_USER", "") if live else "demo@example.com"
    host = os.getenv("AGENTOPS_SMTP_HOST", "")
    if live and (not host or not sender):
        raise ValueError("Set AGENTOPS_SMTP_HOST and AGENTOPS_SMTP_USER first.")
    recipient = input("Recipient (blank cancels): ").strip()
    if not recipient:
        return {"status": "cancelled"}
    msg = build_message(report, sender, recipient)
    attachment = next(msg.iter_attachments())
    print("From:", msg["From"])
    print("To:", msg["To"])
    print("Subject:", msg["Subject"])
    print(msg.get_body().get_content())
    print("PDF:", report["report_path"])
    print("Attachment bytes:", len(attachment.get_payload(decode=True)))
    if live:
        print("SMTP server:", host, "port 465")
    phrase = f"SEND {recipient}" if live else "APPROVE"
    if input(f"Type {phrase} to proceed, anything else cancels: ") != phrase:
        return {"status": "cancelled"}
    if not live:
        return {"status": "dry_run_approved", "sent": False}

    password = getpass("SMTP password (blank cancels): ")
    if not password:
        return {"status": "cancelled"}
    # Send the in-memory message reviewed above. Never reopen the attachment.
    try:
        with smtplib.SMTP_SSL(host, 465, context=ssl.create_default_context(), timeout=30) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg, from_addr=sender, to_addrs=[recipient])
    except OSError:
        return {"status": "SMTP submission unconfirmed. Check before retrying."}
    return {"status": "accepted_by_smtp", "message_id": str(msg["Message-ID"])}


def preview_report_email():
    """Generate a full report for a local dry-run preview."""
    return review_report(generate_pdf_report())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Enable confirmed SMTP submission")
    args = parser.parse_args()
    try:
        print(review_report(generate_pdf_report(), live=args.live))
    except (EOFError, KeyboardInterrupt):
        print("Stopped. If SMTP was in progress, check before retrying.")
    except ValueError as error:
        print("Email setup error:", error)


if __name__ == "__main__":
    main()
