# ============================================================
# AGENTOPS - INTELLIGENT ROUTER TESTS
# ============================================================

import unittest

from unittest.mock import Mock

from agents.router import (
    route_question,
    parse_intent
)

from agents.graph import build_graph


# ============================================================
# 1. INTENT ROUTER TESTS
# ============================================================

class IntentRouterTests(unittest.TestCase):

    # --------------------------------------------------------
    # TEST 1 - Historical routing
    # --------------------------------------------------------

    def test_historical_intent(self):

        classifier = Mock(

            return_value='{"intent": "historical"}'
        )

        result = route_question(

            {
                "question": "Which courier is the worst?"
            },

            classifier=classifier
        )

        self.assertEqual(
            result["intent"],
            "historical"
        )

        self.assertEqual(
            result["route"],
            "historical_agent"
        )

    # --------------------------------------------------------
    # TEST 2 - Prediction routing
    # --------------------------------------------------------

    def test_prediction_intent(self):

        classifier = Mock(

            return_value='{"intent": "prediction"}'
        )

        result = route_question(

            {
                "question": "Predict delivery risk."
            },

            classifier=classifier
        )

        self.assertEqual(
            result["route"],
            "prediction_agent"
        )

    # --------------------------------------------------------
    # TEST 3 - Report routing
    # --------------------------------------------------------

    def test_report_intent(self):

        classifier = Mock(

            return_value='{"intent": "report"}'
        )

        result = route_question(

            {
                "question": "Generate a PDF."
            },

            classifier=classifier
        )

        self.assertEqual(
            result["route"],
            "report_agent"
        )

    # --------------------------------------------------------
    # TEST 4 - Email routing
    # --------------------------------------------------------

    def test_email_intent(self):

        classifier = Mock(

            return_value='{"intent": "email"}'
        )

        result = route_question(

            {
                "question": "Draft an email."
            },

            classifier=classifier
        )

        self.assertEqual(
            result["route"],
            "email_agent"
        )

    # --------------------------------------------------------
    # TEST 5 - Invalid JSON handling
    # --------------------------------------------------------

    def test_invalid_json(self):

        classifier = Mock(

            return_value="Invalid response"
        )

        result = route_question(

            {
                "question": "Analyze my orders."
            },

            classifier=classifier
        )

        self.assertEqual(
            result["routing_method"],
            "fallback"
        )

        self.assertEqual(
            result["route"],
            "general_agent"
        )

    # --------------------------------------------------------
    # TEST 6 - Unsupported intent handling
    # --------------------------------------------------------

    def test_unsupported_intent(self):

        with self.assertRaises(ValueError):

            parse_intent(

                '{"intent": "unknown_action"}'
            )

    # --------------------------------------------------------
    # TEST 7 - Rule-based routing
    # --------------------------------------------------------

    def test_rule_based_routing(self):

        classifier = Mock()

        result = route_question(

            {
                "question": "/compare"
            },

            classifier=classifier
        )

        self.assertEqual(
            result["route"],
            "compare"
        )

        classifier.assert_not_called()

    # --------------------------------------------------------
    # TEST 8 - Empty input
    # --------------------------------------------------------

    def test_empty_question(self):

        classifier = Mock()

        result = route_question(

            {
                "question": " "
            },

            classifier=classifier
        )

        self.assertEqual(
            result["route"],
            "stop"
        )

        classifier.assert_not_called()

    # --------------------------------------------------------
    # TEST 9 - Gemini failure
    # --------------------------------------------------------

    def test_classifier_failure(self):

        classifier = Mock(

            side_effect=RuntimeError(
                "API unavailable"
            )
        )

        result = route_question(

            {
                "question": "Show delivery information."
            },

            classifier=classifier
        )

        self.assertEqual(
            result["routing_method"],
            "fallback"
        )

    # --------------------------------------------------------
    # TEST 10 - Natural language parallel workflow
    # --------------------------------------------------------

    def test_natural_language_comparison(self):

        history = Mock(

            return_value={

                "total_delivered": 9000,

                "delayed_orders": 2497
            }
        )

        risk = Mock(

            return_value={

                "total_pending_orders": 1000,

                "total_flagged_orders": 513
            }
        )

        agent = Mock()

        classifier = Mock(

            return_value='{"intent": "comparison"}'
        )

        app = build_graph(

            history=history,

            risk=risk,

            agent=agent,

            classifier=classifier
        )

        result = app.invoke(

            {
                "question":
                    "Compare historical delays with predicted risk."
            }
        )

        self.assertEqual(
            result["intent"],
            "comparison"
        )

        self.assertIn(
            "27.74%",
            result["answer"]
        )

        self.assertIn(
            "51.30%",
            result["answer"]
        )

        history.assert_called_once()

        risk.assert_called_once()

        agent.assert_not_called()


# ============================================================
# 2. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    unittest.main()