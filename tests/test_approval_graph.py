# ============================================================
# AGENTOPS - APPROVAL AND RETRY TESTS
# ============================================================

import unittest

from unittest.mock import Mock

from langgraph.types import Command

from agents.graph import (
    create_session_config
)

from agents.approval_graph import (
    build_approval_graph
)


class ApprovalGraphTests(unittest.TestCase):

    # ========================================================
    # 1. TEST SETUP
    # ========================================================

    def setUp(self):

        self.message = object()

        self.prepare = Mock(

            return_value=(

                self.message,

                "Test email preview"
            )
        )

        self.submit = Mock(

            return_value={

                "status": "accepted_by_smtp",

                "answer": "Email accepted."
            }
        )

        self.risk_data = {

            "total_pending_orders": 1000,

            "high_risk_orders": 32,

            "medium_risk_orders": 481,

            "low_risk_orders": 487,

            "total_flagged_orders": 513
        }

        self.risk = Mock(

            return_value=self.risk_data
        )

        self.app = build_approval_graph(

            prepare_fn=self.prepare,

            submit_fn=self.submit,

            risk_fn=self.risk,

            retry_interval=0.01
        )

        self.config = create_session_config()

    # ========================================================
    # 2. HELPER FUNCTIONS
    # ========================================================

    def prepare_request(self, live=True):

        return self.app.invoke(

            {

                "task": "email",

                "live": live,

                "sender": "sender@example.com",

                "recipient": "manager@example.com"
            },

            config=self.config
        )

    def resume_request(self, decision):

        return self.app.invoke(

            Command(

                resume=decision
            ),

            config=self.config
        )

    def execute_risk(self):

        return self.app.invoke(

            {

                "task": "risk"
            },

            config=self.config
        )

    # ========================================================
    # TEST 1 - Workflow interruption
    # ========================================================

    def test_workflow_interrupt(self):

        result = self.prepare_request()

        self.assertTrue(

            result.get("__interrupt__")
        )

        self.submit.assert_not_called()

    # ========================================================
    # TEST 2 - Human approval
    # ========================================================

    def test_human_approval(self):

        self.prepare_request()

        result = self.resume_request(True)

        self.assertEqual(

            result["status"],

            "accepted_by_smtp"
        )

        self.submit.assert_called_once_with(

            self.message
        )

    # ========================================================
    # TEST 3 - Human rejection
    # ========================================================

    def test_human_rejection(self):

        self.prepare_request()

        result = self.resume_request(False)

        self.assertEqual(

            result["status"],

            "cancelled"
        )

        self.submit.assert_not_called()

    # ========================================================
    # TEST 4 - Invalid approval
    # ========================================================

    def test_invalid_approval(self):

        self.prepare_request()

        result = self.resume_request(

            "YES"
        )

        self.assertEqual(

            result["status"],

            "cancelled"
        )

        self.submit.assert_not_called()

    # ========================================================
    # TEST 5 - Dry run protection
    # ========================================================

    def test_dry_run(self):

        self.prepare_request(

            live=False
        )

        result = self.resume_request(True)

        self.assertEqual(

            result["status"],

            "dry_run_approved"
        )

        self.submit.assert_not_called()

    # ========================================================
    # TEST 6 - Avoid duplicate PDF generation
    # ========================================================

    def test_single_email_preparation(self):

        self.prepare_request()

        self.resume_request(True)

        self.prepare.assert_called_once()

    # ========================================================
    # TEST 7 - Preparation failure
    # ========================================================

    def test_preparation_failure(self):

        self.prepare.side_effect = RuntimeError(

            "PDF generation failed"
        )

        result = self.prepare_request()

        self.assertEqual(

            result["status"],

            "preparation_failed"
        )

        self.submit.assert_not_called()

    # ========================================================
    # TEST 8 - Successful risk analysis
    # ========================================================

    def test_risk_analysis(self):

        result = self.execute_risk()

        self.assertEqual(

            result["status"],

            "success"
        )

        self.assertEqual(

            result["risk_summary"]["total_pending_orders"],

            1000
        )

        self.risk.assert_called_once()

    # ========================================================
    # TEST 9 - Retry after two failures
    # ========================================================

    def test_retry_success(self):

        self.risk.side_effect = [

            TimeoutError("First failure"),

            ConnectionError("Second failure"),

            self.risk_data
        ]

        result = self.execute_risk()

        self.assertEqual(

            result["status"],

            "success"
        )

        self.assertEqual(

            self.risk.call_count,

            3
        )

    # ========================================================
    # TEST 10 - Retry limit
    # ========================================================

    def test_retry_exhaustion(self):

        self.risk.side_effect = TimeoutError(

            "Service unavailable"
        )

        with self.assertRaises(TimeoutError):

            self.execute_risk()

        self.assertEqual(

            self.risk.call_count,

            3
        )

    # ========================================================
    # TEST 11 - No retry on invalid data
    # ========================================================

    def test_invalid_data_no_retry(self):

        self.risk.side_effect = ValueError(

            "Invalid data"
        )

        with self.assertRaises(ValueError):

            self.execute_risk()

        self.risk.assert_called_once()

    # ========================================================
    # TEST 12 - No automatic email retry
    # ========================================================

    def test_email_submission_failure(self):

        self.submit.side_effect = TimeoutError(

            "SMTP timeout"
        )

        self.prepare_request()

        result = self.resume_request(True)

        self.assertEqual(

            result["status"],

            "submission_unconfirmed"
        )

        self.submit.assert_called_once()

    # ========================================================
    # TEST 13 - Invalid risk distribution
    # ========================================================

    def test_invalid_risk_distribution(self):

        self.risk.return_value = {

            **self.risk_data,

            "high_risk_orders": 500
        }

        with self.assertRaises(ValueError):

            self.execute_risk()

        self.risk.assert_called_once()

    # ========================================================
    # TEST 14 - Checkpoint state
    # ========================================================

    def test_checkpoint_state(self):

        self.prepare_request()

        snapshot = self.app.get_state(

            self.config
        )

        self.assertEqual(

            snapshot.values["status"],

            "awaiting_approval"
        )

        self.assertIn(

            "human_approval",

            snapshot.next
        )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    unittest.main()