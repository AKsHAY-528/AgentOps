"""Run from the project root with python -m unittest discover -s tests -p test_report_email.py."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import email_tool as mail


class EmailChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pdf = self.root / "AgentOps_Report_1.pdf"
        self.original = b"%PDF-1.4\nfixture\n%%EOF"
        self.pdf.write_bytes(self.original)
        self.report = dict(status="success", report_name=self.pdf.name,
                           report_path=str(self.pdf), generated_at="2026-12-22",
                           total_pages=5, total_charts=6)
        for item in [patch.object(mail, "PDF_DIR", self.root),
                     patch.dict(os.environ, AGENTOPS_SMTP_USER="me@example.org",
                                AGENTOPS_SMTP_HOST="smtp.example.org"),
                     patch("builtins.print")]:
            item.start()
            self.addCleanup(item.stop)
        mock = patch.object(mail.smtplib, "SMTP_SSL")
        self.smtp = mock.start()
        self.addCleanup(mock.stop)

    def test_cancel_live(self):
        with patch("builtins.input", side_effect=["me@example.org", "no"]):
            self.assertEqual(mail.review_report(self.report, live=True)["status"], "cancelled")
        self.smtp.assert_not_called()

    def test_dry_run(self):
        with patch("builtins.input", side_effect=["me@example.org", "APPROVE"]):
            self.assertFalse(mail.review_report(self.report)["sent"])
        self.smtp.assert_not_called()

    def test_invalid_recipient(self):
        with self.assertRaises(ValueError):
            mail.address("a@example.org\nBcc: b@example.org")

    def test_approved_bytes(self):
        def replace_file(prompt):
            self.pdf.write_bytes(b"changed after preview")
            return "fixture"
        with patch("builtins.input", side_effect=["me@example.org", "SEND me@example.org"]), \
                patch.object(mail, "getpass", side_effect=replace_file):
            result = mail.review_report(self.report, live=True)
        self.assertEqual(result["status"], "accepted_by_smtp")
        send = self.smtp.return_value.__enter__.return_value.send_message
        send.assert_called_once()
        msg = send.call_args.args[0]
        self.assertEqual(next(msg.iter_attachments()).get_payload(decode=True), self.original)
