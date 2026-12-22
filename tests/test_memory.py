# ============================================================
# AGENTOPS - CONVERSATION MEMORY TESTS
# ============================================================

import unittest

from unittest.mock import Mock

from agents.graph import (

    build_memory_graph,

    create_session_config
)


class MemoryTests(unittest.TestCase):

    # ========================================================
    # 1. SETUP
    # ========================================================

    def setUp(self):

        self.classifier = Mock()

        self.orders = [

            {

                "order_id": "TEST001",

                "risk_percentage": 57.05,

                "risk_level": "Medium",

                "delivery_partner": "Courier_D"
            },

            {

                "order_id": "TEST002",

                "risk_percentage": 52.40,

                "risk_level": "Medium",

                "delivery_partner": "Courier_A"
            }
        ]

        self.multi_step = Mock(

            return_value={

                "selected_city": "Pune",

                "selected_city_delay": 29.90,

                "top_risk_orders": self.orders
            }
        )

        self.prediction_tool = Mock(

            return_value=self.orders
        )

        self.base_app = Mock()

        self.base_app.invoke.return_value = {

            "answer": "Normal business response."
        }

        self.app = build_memory_graph(

            classifier=self.classifier,

            multi_step=self.multi_step,

            prediction_tool=self.prediction_tool,

            base_app=self.base_app
        )

        self.config = create_session_config()

    # ========================================================
    # 2. HELPER FUNCTION
    # ========================================================

    def ask(self, question):

        return self.app.invoke(

            {
                "question": question
            },

            config=self.config
        )

    def initialize_city(self):

        self.classifier.return_value = (

            '{"intent":"worst_city_risk","limit":5}'
        )

        return self.ask(

            "Find the worst performing city and its risky orders."
        )

    # ========================================================
    # TEST 1 - Store city
    # ========================================================

    def test_store_city(self):

        result = self.initialize_city()

        self.assertEqual(

            result["selected_city"],

            "Pune"
        )

    # ========================================================
    # TEST 2 - Remember city
    # ========================================================

    def test_remember_city(self):

        self.initialize_city()

        self.classifier.return_value = (

            '{"intent":"follow_up_orders","limit":3}'
        )

        result = self.ask(

            "Show me the top 3 in that city."
        )

        self.assertEqual(

            result["selected_city"],

            "Pune"
        )

        self.prediction_tool.assert_called_once_with(

            city="Pune",

            limit=3
        )

    # ========================================================
    # TEST 3 - Remember delay percentage
    # ========================================================

    def test_remember_delay(self):

        self.initialize_city()

        self.classifier.return_value = (

            '{"intent":"follow_up_delay","limit":5}'
        )

        result = self.ask(

            "What was its delay rate?"
        )

        self.assertIn(

            "29.90%",

            result["answer"]
        )

        self.multi_step.assert_called_once()

    # ========================================================
    # TEST 4 - Clear conversation memory
    # ========================================================

    def test_reset_memory(self):

        self.initialize_city()

        result = self.ask("/reset")

        self.assertIsNone(

            result["selected_city"]
        )

        self.assertEqual(

            result["conversation_history"],

            []
        )

    # ========================================================
    # TEST 5 - Missing context
    # ========================================================

    def test_missing_context(self):

        self.classifier.return_value = (

            '{"intent":"follow_up_orders","limit":3}'
        )

        result = self.ask(

            "Show the top 3 in that city."
        )

        self.assertIn(

            "No previous city",

            result["answer"]
        )

        self.prediction_tool.assert_not_called()

    # ========================================================
    # TEST 6 - Separate conversation sessions
    # ========================================================

    def test_session_isolation(self):

        self.initialize_city()

        second_config = create_session_config()

        result = self.app.invoke(

            {
                "question": "/memory"
            },

            config=second_config
        )

        self.assertIn(

            "Selected City: None",

            result["answer"]
        )

    # ========================================================
    # TEST 7 - Conversation history
    # ========================================================

    def test_history_tracking(self):

        self.initialize_city()

        self.classifier.return_value = (

            '{"intent":"follow_up_delay","limit":5}'
        )

        result = self.ask(

            "What is its delay rate?"
        )

        self.assertEqual(

            len(result["conversation_history"]),

            2
        )

    # ========================================================
    # TEST 8 - Improved recommendations
    # ========================================================

    def test_zero_high_risk_recommendation(self):

        result = self.initialize_city()

        self.assertIn(

            "No high-risk orders",

            result["answer"]
        )

        self.assertNotIn(

            "Prioritize the 0",

            result["answer"]
        )

    # ========================================================
    # TEST 9 - Invalid order limit
    # ========================================================

    def test_invalid_limit(self):

        self.classifier.return_value = (

            '{"intent":"worst_city_risk","limit":50}'
        )

        result = self.ask(

            "Find the worst city and top 50 risky orders."
        )

        self.assertIn(

            "between 1 and 20",

            result["answer"]
        )

        self.multi_step.assert_not_called()

    # ========================================================
    # TEST 10 - Existing workflow compatibility
    # ========================================================

    def test_existing_workflow(self):

        self.classifier.return_value = (

            '{"intent":"normal","limit":5}'
        )

        result = self.ask(

            "Which courier is the worst?"
        )

        self.assertEqual(

            result["answer"],

            "Normal business response."
        )

        self.base_app.invoke.assert_called_once()


if __name__ == "__main__":

    unittest.main()