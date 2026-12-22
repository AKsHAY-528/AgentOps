# ============================================================
# AGENTOPS - MULTI-STEP WORKFLOW UNIT TESTS
# ============================================================

import unittest

from unittest.mock import Mock

from agents.multi_step import build_multi_step_graph


# ============================================================
# 1. MULTI-STEP WORKFLOW TESTS
# ============================================================

class MultiStepWorkflowTests(unittest.TestCase):

    # --------------------------------------------------------
    # Prepare mock data
    # --------------------------------------------------------

    def setUp(self):

        self.city_tool = Mock(

            return_value=[

                {
                    "customer_city": "Mumbai",
                    "delay_percentage": 25.52
                },

                {
                    "customer_city": "Pune",
                    "delay_percentage": 29.90
                },

                {
                    "customer_city": "Delhi",
                    "delay_percentage": 25.64
                }
            ]
        )

        self.prediction_tool = Mock(

            return_value=[

                {
                    "order_id": "TEST001",
                    "customer_city": "Pune",
                    "risk_percentage": 72.50,
                    "risk_level": "High",
                    "delivery_partner": "Courier_D"
                },

                {
                    "order_id": "TEST002",
                    "customer_city": "Pune",
                    "risk_percentage": 45.60,
                    "risk_level": "Medium",
                    "delivery_partner": "Courier_A"
                },

                {
                    "order_id": "TEST003",
                    "customer_city": "Pune",
                    "risk_percentage": 68.20,
                    "risk_level": "High",
                    "delivery_partner": "Courier_B"
                }
            ]
        )

        self.app = build_multi_step_graph(

            city_tool=self.city_tool,

            prediction_tool=self.prediction_tool
        )

    # --------------------------------------------------------
    # TEST 1 - Worst city identification
    # --------------------------------------------------------

    def test_worst_city_selection(self):

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertEqual(

            result["selected_city"],

            "Pune"
        )

        self.assertAlmostEqual(

            result["selected_city_delay"],

            29.90
        )

    # --------------------------------------------------------
    # TEST 2 - Dynamic parameter passing
    # --------------------------------------------------------

    def test_dynamic_parameter_passing(self):

        self.app.invoke(

            {
                "order_limit": 3
            }
        )

        self.prediction_tool.assert_called_once_with(

            city="Pune",

            limit=3
        )

    # --------------------------------------------------------
    # TEST 3 - Risk sorting
    # --------------------------------------------------------

    def test_risk_sorting(self):

        result = self.app.invoke(

            {
                "order_limit": 3
            }
        )

        orders = result["top_risk_orders"]

        self.assertEqual(

            orders[0]["order_id"],

            "TEST001"
        )

        self.assertEqual(

            orders[1]["order_id"],

            "TEST003"
        )

        self.assertEqual(

            orders[2]["order_id"],

            "TEST002"
        )

    # --------------------------------------------------------
    # TEST 4 - Order limit
    # --------------------------------------------------------

    def test_order_limit(self):

        result = self.app.invoke(

            {
                "order_limit": 2
            }
        )

        self.assertEqual(

            len(result["top_risk_orders"]),

            2
        )

    # --------------------------------------------------------
    # TEST 5 - Invalid order limit
    # --------------------------------------------------------

    def test_invalid_order_limit(self):

        result = self.app.invoke(

            {
                "order_limit": 50
            }
        )

        self.assertIn(

            "error",

            result
        )

        self.city_tool.assert_not_called()

        self.prediction_tool.assert_not_called()

    # --------------------------------------------------------
    # TEST 6 - Empty database results
    # --------------------------------------------------------

    def test_empty_city_data(self):

        self.city_tool.return_value = []

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertIn(

            "error",

            result
        )

        self.prediction_tool.assert_not_called()

    # --------------------------------------------------------
    # TEST 7 - Empty prediction results
    # --------------------------------------------------------

    def test_empty_predictions(self):

        self.prediction_tool.return_value = []

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertIn(

            "error",

            result
        )

        self.assertIn(

            "No pending orders",

            result["answer"]
        )

    # --------------------------------------------------------
    # TEST 8 - Database failure
    # --------------------------------------------------------

    def test_database_failure(self):

        self.city_tool.side_effect = RuntimeError(

            "Database unavailable"
        )

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertIn(

            "error",

            result
        )

        self.prediction_tool.assert_not_called()

    # --------------------------------------------------------
    # TEST 9 - Prediction failure
    # --------------------------------------------------------

    def test_prediction_failure(self):

        self.prediction_tool.side_effect = RuntimeError(

            "ML model unavailable"
        )

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertIn(

            "error",

            result
        )

        self.assertIn(

            "Prediction retrieval failed",

            result["answer"]
        )

    # --------------------------------------------------------
    # TEST 10 - Execution history
    # --------------------------------------------------------

    def test_execution_history(self):

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        steps = result["execution_steps"]

        self.assertEqual(

            len(steps),

            4
        )

        self.assertIn(

            "Executed get_city_performance",

            steps
        )

    # --------------------------------------------------------
    # TEST 11 - Dynamic city selection
    # --------------------------------------------------------

    def test_dynamic_city_change(self):

        self.city_tool.return_value = [

            {
                "customer_city": "Mumbai",
                "delay_percentage": 45.00
            },

            {
                "customer_city": "Pune",
                "delay_percentage": 29.90
            }
        ]

        self.prediction_tool.return_value = [

            {
                "order_id": "TEST004",
                "customer_city": "Mumbai",
                "risk_percentage": 76.80,
                "risk_level": "High",
                "delivery_partner": "Courier_D"
            }
        ]

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertEqual(

            result["selected_city"],

            "Mumbai"
        )

        self.prediction_tool.assert_called_once_with(

            city="Mumbai",

            limit=5
        )

    # --------------------------------------------------------
    # TEST 12 - Incorrect prediction city
    # --------------------------------------------------------

    def test_wrong_prediction_city(self):

        self.prediction_tool.return_value = [

            {
                "order_id": "TEST005",
                "customer_city": "Delhi",
                "risk_percentage": 75.00,
                "risk_level": "High",
                "delivery_partner": "Courier_A"
            }
        ]

        result = self.app.invoke(

            {
                "order_limit": 5
            }
        )

        self.assertIn(

            "error",

            result
        )


# ============================================================
# 2. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    unittest.main()