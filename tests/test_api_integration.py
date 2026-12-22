# ============================================================
# AGENTOPS - FASTAPI INTEGRATION TESTS
# ============================================================

import unittest
import tempfile

from pathlib import Path

from unittest.mock import (
    Mock,
    patch
)

from fastapi.testclient import TestClient

from api.main import app

from api.session_manager import (
    SESSIONS,
    SESSION_LOCK
)


# ============================================================
# 1. API INTEGRATION TEST CLASS
# ============================================================

class AgentOpsAPITests(unittest.TestCase):

    # ========================================================
    # 2. TEST SETUP
    # ========================================================

    def setUp(self):

        self.client = TestClient(app)

        self.addCleanup(
            self.client.close
        )

        # Track sessions created during this test

        self.tokens = []

        self.addCleanup(
            self.cleanup_sessions
        )

        # Temporary PDF directory

        self.temp_dir = tempfile.TemporaryDirectory()

        self.addCleanup(
            self.temp_dir.cleanup
        )

        self.pdf_dir = Path(
            self.temp_dir.name
        )

        self.pdf_path = (

            self.pdf_dir /

            "AgentOps_Report_20261223_120000_123456.pdf"
        )

        # Minimal PDF fixture for API transport tests

        self.pdf_path.write_bytes(

            b"%PDF-1.4\n"
            b"AgentOps test document\n"
            b"%%EOF"
        )

        # Replace PDF directory references

        report_directory_patch = patch(

            "api.routes.reports.PDF_DIR",

            self.pdf_dir
        )

        report_directory_patch.start()

        self.addCleanup(
            report_directory_patch.stop
        )

        email_directory_patch = patch(

            "tools.email_tool.PDF_DIR",

            self.pdf_dir
        )

        email_directory_patch.start()

        self.addCleanup(
            email_directory_patch.stop
        )

        # ----------------------------------------------------
        # Mock historical data
        # ----------------------------------------------------

        self.overall_data = {

            "total_delivered": 9000,

            "delayed_orders": 2497,

            "delay_percentage": 27.74
        }

        self.city_data = [

            {
                "customer_city": "Pune",

                "total_orders": 903,

                "delayed_orders": 270,

                "delay_percentage": 29.90
            }
        ]

        self.partner_data = [

            {
                "delivery_partner": "Courier_D",

                "total_orders": 2212,

                "delayed_orders": 790,

                "delay_percentage": 35.71
            }
        ]

        # ----------------------------------------------------
        # Mock ML prediction data
        # ----------------------------------------------------

        self.risk_data = {

            "total_pending_orders": 1000,

            "high_risk_orders": 32,

            "medium_risk_orders": 481,

            "low_risk_orders": 487,

            "total_flagged_orders": 513,

            "flagged_order_percentage": 51.3,

            "average_risk_percentage": 27.56,

            "flagged_order_value": 13953049.0,

            "high_risk_order_value": 1136597.0
        }

        self.order_data = {

            "order_id": "ORD09597",

            "customer_city": "Bengaluru",

            "delivery_partner": "Courier_A",

            "risk_percentage": 64.96,

            "risk_level": "High",

            "recommended_action":
                "Prioritize manual review"
        }

        # ----------------------------------------------------
        # Mock PDF result
        # ----------------------------------------------------

        self.report_data = {

            "status": "success",

            "report_name": self.pdf_path.name,

            "report_path": str(self.pdf_path),

            "total_pages": 5,

            "total_charts": 6,

            "file_size_kb": 1.0,

            "generated_at": "2026-12-23T12:00:00"
        }

    # ========================================================
    # 3. HELPER FUNCTIONS
    # ========================================================

    def cleanup_sessions(self):

        with SESSION_LOCK:

            for token in self.tokens:

                SESSIONS.pop(
                    token,
                    None
                )

    def create_test_session(self):

        response = self.client.post(

            "/chat/session"
        )

        self.assertEqual(

            response.status_code,

            201
        )

        token = response.json()["session_token"]

        self.tokens.append(token)

        return {

            "X-Session-Token": token
        }

    def generate_test_report(self, headers):

        with patch(

            "api.routes.reports.generate_pdf_report",

            return_value=self.report_data

        ):

            response = self.client.post(

                "/reports/generate",

                headers=headers
            )

        self.assertEqual(

            response.status_code,

            201
        )

        return response.json()["report_id"]

    def generate_test_draft(self, headers):

        report_id = self.generate_test_report(

            headers
        )

        response = self.client.post(

            "/email/preview",

            headers=headers,

            json={

                "recipient": "manager@example.com",

                "report_id": report_id
            }
        )

        self.assertEqual(

            response.status_code,

            201
        )

        return response.json()["draft_id"]


    # ========================================================
    # SECTION A - SYSTEM ENDPOINTS
    # ========================================================

    # TEST 01

    def test_01_home(self):

        response = self.client.get("/")

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["application"],
            "AgentOps"
        )

    # TEST 02

    def test_02_health(self):

        response = self.client.get(
            "/health"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["status"],
            "healthy"
        )

    # TEST 03

    def test_03_swagger_documentation(self):

        response = self.client.get(
            "/docs"
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertIn(
            "swagger-ui",
            response.text.lower()
        )


    # ========================================================
    # SECTION B - DATABASE ANALYTICS
    # ========================================================

    # TEST 04

    def test_04_overall_analytics(self):

        with patch(

            "api.routes.analytics.execute_database_tool",

            return_value=[self.overall_data]

        ):

            response = self.client.get(

                "/analytics/overall"
            )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["total_delivered"],
            9000
        )

    # TEST 05

    def test_05_city_analytics(self):

        with patch(

            "api.routes.analytics.execute_database_tool",

            return_value=self.city_data

        ):

            response = self.client.get(

                "/analytics/cities"
            )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()[0]["customer_city"],
            "Pune"
        )

    # TEST 06

    def test_06_partner_analytics(self):

        with patch(

            "api.routes.analytics.execute_database_tool",

            return_value=self.partner_data

        ):

            response = self.client.get(

                "/analytics/partners"
            )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()[0]["delivery_partner"],
            "Courier_D"
        )

    # TEST 07

    def test_07_historical_delay_rate(self):

        with patch(

            "api.routes.analytics.execute_database_tool",

            return_value=[self.overall_data]

        ):

            response = self.client.get(

                "/analytics/overall"
            )

        self.assertAlmostEqual(

            response.json()["delay_percentage"],

            27.74
        )

    # TEST 08

    def test_08_database_failure(self):

        failing_function = Mock(

            side_effect=RuntimeError(
                "Database unavailable"
            )
        )

        with patch.dict(

            "api.routes.analytics.DATABASE_TOOLS",

            {

                "get_overall_performance":
                    failing_function
            }

        ):

            with self.assertLogs(

                "api.routes.analytics",

                level="ERROR"

            ):

                response = self.client.get(

                    "/analytics/overall"
                )

        self.assertEqual(
            response.status_code,
            500
        )


    # ========================================================
    # SECTION C - ML PREDICTIONS
    # ========================================================

    # TEST 09

    def test_09_risk_summary(self):

        with patch(

            "api.routes.predictions.get_risk_summary",

            return_value=self.risk_data

        ):

            response = self.client.get(

                "/predictions/summary"
            )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["high_risk_orders"],
            32
        )

    # TEST 10

    def test_10_individual_prediction(self):

        with patch(

            "api.routes.predictions.get_order_prediction",

            return_value=self.order_data

        ):

            response = self.client.get(

                "/predictions/order/ORD09597"
            )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["risk_level"],
            "High"
        )

    # TEST 11

    def test_11_invalid_order(self):

        with patch(

            "api.routes.predictions.get_order_prediction",

            return_value={

                "message": "Pending order not found."
            }

        ):

            response = self.client.get(

                "/predictions/order/ORD99999"
            )

        self.assertEqual(
            response.status_code,
            404
        )

    # TEST 12

    def test_12_top_orders(self):

        with patch(

            "api.routes.predictions.get_top_risk_orders",

            return_value=[self.order_data]

        ) as mock_prediction:

            response = self.client.get(

                "/predictions/top",

                params={

                    "limit": 3,

                    "city": "Bengaluru"
                }
            )

        self.assertEqual(
            response.status_code,
            200
        )

        mock_prediction.assert_called_once_with(

            limit=3,

            city="Bengaluru"
        )

    # TEST 13

    def test_13_invalid_maximum_limit(self):

        response = self.client.get(

            "/predictions/top",

            params={

                "limit": 100
            }
        )

        self.assertEqual(
            response.status_code,
            422
        )

    # TEST 14

    def test_14_invalid_minimum_limit(self):

        response = self.client.get(

            "/predictions/top",

            params={

                "limit": 0
            }
        )

        self.assertEqual(
            response.status_code,
            422
        )


    # ========================================================
    # SECTION D - CHAT AND MEMORY
    # ========================================================

    # TEST 15

    def test_15_create_session(self):

        headers = self.create_test_session()

        self.assertIn(

            "X-Session-Token",

            headers
        )

    # TEST 16

    def test_16_missing_session(self):

        response = self.client.post(

            "/chat/ask",

            json={

                "question": "Hello"
            }
        )

        self.assertEqual(
            response.status_code,
            401
        )

    # TEST 17

    def test_17_ask_question(self):

        headers = self.create_test_session()

        token = headers["X-Session-Token"]

        session = SESSIONS[token]

        with patch.object(

            session.graph,

            "invoke",

            return_value={

                "answer": "Courier_D",

                "intent": "historical",

                "route": "base_workflow"
            }

        ):

            response = self.client.post(

                "/chat/ask",

                headers=headers,

                json={

                    "question":
                        "Which courier performs worst?"
                }
            )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["answer"],
            "Courier_D"
        )

    # TEST 18

    def test_18_empty_conversation_memory(self):

        headers = self.create_test_session()

        response = self.client.get(

            "/chat/memory",

            headers=headers
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["total_conversations"],
            0
        )

    # TEST 19

    def test_19_delete_session(self):

        headers = self.create_test_session()

        response = self.client.delete(

            "/chat/session",

            headers=headers
        )

        self.assertEqual(
            response.status_code,
            200
        )

        second_response = self.client.get(

            "/chat/memory",

            headers=headers
        )

        self.assertEqual(
            second_response.status_code,
            401
        )


    # ========================================================
    # SECTION E - PDF REPORTING
    # ========================================================

    # TEST 20

    def test_20_generate_report(self):

        headers = self.create_test_session()

        report_id = self.generate_test_report(

            headers
        )

        self.assertTrue(report_id)

    # TEST 21

    def test_21_list_reports(self):

        headers = self.create_test_session()

        self.generate_test_report(headers)

        response = self.client.get(

            "/reports/",

            headers=headers
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(
            response.json()["total_reports"],
            1
        )

    # TEST 22

    def test_22_download_report(self):

        headers = self.create_test_session()

        report_id = self.generate_test_report(

            headers
        )

        response = self.client.get(

            f"/reports/{report_id}/download",

            headers=headers
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(

            response.headers["content-type"],

            "application/pdf"
        )

        self.assertEqual(

            response.content,

            self.pdf_path.read_bytes()
        )

    # TEST 23

    def test_23_invalid_report(self):

        headers = self.create_test_session()

        response = self.client.get(

            "/reports/invalid-id/download",

            headers=headers
        )

        self.assertEqual(
            response.status_code,
            404
        )


    # ========================================================
    # SECTION F - EMAIL APPROVAL
    # ========================================================

    # TEST 24

    def test_24_email_preview(self):

        headers = self.create_test_session()

        draft_id = self.generate_test_draft(

            headers
        )

        response = self.client.get(

            f"/email/{draft_id}",

            headers=headers
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(

            response.json()["status"],

            "awaiting_approval"
        )

        self.assertFalse(

            response.json()["sent"]
        )

    # TEST 25

    def test_25_email_approval(self):

        headers = self.create_test_session()

        draft_id = self.generate_test_draft(

            headers
        )

        response = self.client.post(

            f"/email/{draft_id}/decision",

            headers=headers,

            json={

                "decision": "approve"
            }
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(

            response.json()["status"],

            "dry_run_approved"
        )

        self.assertFalse(

            response.json()["sent"]
        )

    # TEST 26

    def test_26_email_rejection(self):

        headers = self.create_test_session()

        draft_id = self.generate_test_draft(

            headers
        )

        response = self.client.post(

            f"/email/{draft_id}/decision",

            headers=headers,

            json={

                "decision": "reject"
            }
        )

        self.assertEqual(
            response.status_code,
            200
        )

        self.assertEqual(

            response.json()["status"],

            "cancelled"
        )

    # TEST 27

    def test_27_duplicate_approval(self):

        headers = self.create_test_session()

        draft_id = self.generate_test_draft(

            headers
        )

        endpoint = f"/email/{draft_id}/decision"

        first_response = self.client.post(

            endpoint,

            headers=headers,

            json={

                "decision": "approve"
            }
        )

        self.assertEqual(

            first_response.status_code,

            200
        )

        second_response = self.client.post(

            endpoint,

            headers=headers,

            json={

                "decision": "approve"
            }
        )

        self.assertEqual(

            second_response.status_code,

            409
        )

    # TEST 28

    def test_28_invalid_email_address(self):

        headers = self.create_test_session()

        response = self.client.post(

            "/email/preview",

            headers=headers,

            json={

                "recipient": "invalid-email",

                "report_id": "test-report"
            }
        )

        self.assertEqual(
            response.status_code,
            422
        )


    # ========================================================
    # SECTION G - SESSION ISOLATION
    # ========================================================

    # TEST 29

    def test_29_report_session_isolation(self):

        session_one = self.create_test_session()

        session_two = self.create_test_session()

        report_id = self.generate_test_report(

            session_one
        )

        response = self.client.get(

            f"/reports/{report_id}/download",

            headers=session_two
        )

        self.assertEqual(
            response.status_code,
            404
        )

    # TEST 30

    def test_30_email_session_isolation(self):

        session_one = self.create_test_session()

        session_two = self.create_test_session()

        draft_id = self.generate_test_draft(

            session_one
        )

        response = self.client.get(

            f"/email/{draft_id}",

            headers=session_two
        )

        self.assertEqual(
            response.status_code,
            404
        )


# ============================================================
# 4. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    unittest.main()