# ============================================================
# AGENTOPS - LANGGRAPH WORKFLOW UNIT TESTS
# ============================================================

import unittest

from unittest.mock import Mock

from agents.graph import build_graph


class RoutingTests(unittest.TestCase):

    # ========================================================
    # TEST SETUP
    # ========================================================

    def setUp(self):

        self.history = Mock(

            return_value={

                "total_delivered": 9000,

                "delayed_orders": 2497
            }
        )

        self.risk = Mock(

            return_value={

                "total_pending_orders": 1000,

                "total_flagged_orders": 513
            }
        )

        self.agent = Mock(

            return_value="Courier_D"
        )

        # Prevent real Gemini API calls

        self.classifier = Mock(

            return_value='{"intent": "historical"}'
        )

        self.app = build_graph(

            history=self.history,

            risk=self.risk,

            agent=self.agent,

            classifier=self.classifier
        )

    # ========================================================
    # TEST 1 - PARALLEL EXECUTION
    # ========================================================

    def test_comparison(self):

        result = self.app.invoke(

            {
                "question": "/compare"
            }
        )

        self.assertIn(

            "27.74%",

            result["answer"]
        )

        self.assertIn(

            "51.30%",

            result["answer"]
        )

        self.history.assert_called_once()

        self.risk.assert_called_once()

        self.agent.assert_not_called()

        self.classifier.assert_not_called()

    # ========================================================
    # TEST 2 - NORMAL QUESTION
    # ========================================================

    def test_question(self):

        result = self.app.invoke(

            {
                "question": "Which courier?"
            }
        )

        self.assertEqual(

            result["answer"],

            "Courier_D"
        )

        self.agent.assert_called_once_with(

            "Which courier?"
        )

        self.classifier.assert_called_once_with(

            "Which courier?"
        )

        self.history.assert_not_called()

        self.risk.assert_not_called()

    # ========================================================
    # TEST 3 - EMPTY INPUT
    # ========================================================

    def test_blank(self):

        result = self.app.invoke(

            {
                "question": " "
            }
        )

        self.assertEqual(

            result["route"],

            "stop"
        )

        self.agent.assert_not_called()

        self.classifier.assert_not_called()

    # ========================================================
    # TEST 4 - ZERO PENDING ORDERS
    # ========================================================

    def test_no_pending_orders(self):

        self.risk.return_value = {

            "total_pending_orders": 0,

            "total_flagged_orders": 0
        }

        result = self.app.invoke(

            {
                "question": "/compare"
            }
        )

        self.assertIn(

            "N/A",

            result["answer"]
        )


if __name__ == "__main__":

    unittest.main()