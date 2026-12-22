# ============================================================
# AGENTOPS - LANGGRAPH WORKFLOW UNIT TESTS
# ============================================================

import unittest

from unittest.mock import Mock

from agents.graph import build_graph


# ============================================================
# 1. LANGGRAPH TEST CLASS
# ============================================================

class RoutingTests(unittest.TestCase):

    # --------------------------------------------------------
    # Prepare mock data before every test
    # --------------------------------------------------------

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

        self.app = build_graph(

            self.history,

            self.risk,

            self.agent
        )

    # --------------------------------------------------------
    # TEST 1 - Parallel SQL and ML execution
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # TEST 2 - Normal Gemini question
    # --------------------------------------------------------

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

        self.history.assert_not_called()

        self.risk.assert_not_called()

    # --------------------------------------------------------
    # TEST 3 - Empty input handling
    # --------------------------------------------------------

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

    # --------------------------------------------------------
    # TEST 4 - Division by zero handling
    # --------------------------------------------------------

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


# ============================================================
# 2. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    unittest.main()