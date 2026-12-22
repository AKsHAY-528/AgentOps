# ============================================================
# AGENTOPS - MULTI-STEP TOOL EXECUTION
# ============================================================

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from agents.state import AgentState


# ============================================================
# 1. DATABASE TOOL CONNECTION
# ============================================================

def fetch_city_performance():

    from tools.database_tool import DATABASE_TOOLS

    return DATABASE_TOOLS[
        "get_city_performance"
    ]()


# ============================================================
# 2. ML PREDICTION TOOL CONNECTION
# ============================================================

def fetch_risky_orders(city, limit):

    from tools.prediction_tool import (
        get_top_risk_orders
    )

    return get_top_risk_orders(

        city=city,

        limit=limit
    )


# ============================================================
# 3. IDENTIFY WORST PERFORMING CITY
# ============================================================

def identify_worst_city(state: AgentState):

    cities = state["city_performance"]

    if not cities:

        return {

            "error": "No city performance data available."
        }

    # Dynamically identify the highest delay rate

    worst_city = max(

        cities,

        key=lambda row: float(
            row["delay_percentage"]
        )
    )

    selected_city = worst_city["customer_city"]

    delay_percentage = float(
        worst_city["delay_percentage"]
    )

    return {

        "selected_city": selected_city,

        "selected_city_delay": delay_percentage,

        "execution_steps": [

            *state.get("execution_steps", []),

            "Identified worst performing city"
        ]
    }


# ============================================================
# 4. CHECK WORKFLOW STATUS
# ============================================================

def check_status(state: AgentState):

    if state.get("error"):

        return "error"

    return "continue"


# ============================================================
# 5. GENERATE MULTI-STEP RESPONSE
# ============================================================

def generate_summary(state: AgentState):

    city = state["selected_city"]

    delay_rate = state["selected_city_delay"]

    orders = state["top_risk_orders"]

    answer = [

        "MULTI-STEP BUSINESS ANALYSIS",

        "",

        "HISTORICAL DELIVERY PERFORMANCE",

        "",

        f"Worst performing city: {city}",

        f"Historical delay rate: {delay_rate:.2f}%",

        "",

        "MACHINE LEARNING PREDICTIONS",

        "",

        f"Top {len(orders)} pending orders by risk in {city}",

        ""
    ]

    # Format individual order information

    for index, order in enumerate(

        orders,

        start=1
    ):

        order_id = order["order_id"]

        risk_percentage = float(
            order["risk_percentage"]
        )

        risk_level = order["risk_level"]

        partner = order["delivery_partner"]

        answer.append(

            f"{index}. {order_id} | "

            f"Risk: {risk_percentage:.2f}% | "

            f"Level: {risk_level} | "

            f"Partner: {partner}"
        )

    # Count high-risk orders in the selected results

    high_risk_count = sum(

        order["risk_level"] == "High"

        for order in orders
    )

    answer.extend([

        "",

        "OPERATIONAL RECOMMENDATIONS",

        "",

        f"Review delivery operations in {city}.",

        f"Prioritize the {high_risk_count} high-risk "
        f"orders in this list.",

        "Monitor remaining flagged orders.",

        "",

        "Predicted risk does not guarantee a delivery delay."
    ])

    return {

        "answer": "\n".join(answer),

        "execution_steps": [

            *state.get("execution_steps", []),

            "Generated combined business response"
        ]
    }


# ============================================================
# 6. ERROR HANDLING NODE
# ============================================================

def handle_error(state: AgentState):

    error_message = state.get(

        "error",

        "An unexpected workflow error occurred."
    )

    return {

        "answer": (

            "Unable to complete the analysis.\n"

            f"Reason: {error_message}"
        ),

        "execution_steps": [

            *state.get("execution_steps", []),

            "Handled workflow error"
        ]
    }


# ============================================================
# 7. BUILD MULTI-STEP LANGGRAPH WORKFLOW
# ============================================================

def build_multi_step_graph(

    city_tool=fetch_city_performance,

    prediction_tool=fetch_risky_orders

):

    graph = StateGraph(AgentState)

    # --------------------------------------------------------
    # NODE 1 - Fetch city performance
    # --------------------------------------------------------

    def city_node(state):

        limit = state.get(
            "order_limit",
            5
        )

        if type(limit) is not int or not 1 <= limit <= 20:

            return {

                "error":
                    "Order limit must be between 1 and 20."
            }

        try:

            result = city_tool()

            if not isinstance(result, list) or not result:

                return {

                    "error":
                        "No historical city data available."
                }

            # Validate the expected SQL fields

            for row in result:

                if not isinstance(row, dict):

                    raise ValueError(
                        "Invalid city record."
                    )

                city = row["customer_city"]

                percentage = float(
                    row["delay_percentage"]
                )

                if not isinstance(city, str) or not city.strip():

                    raise ValueError(
                        "Invalid city name."
                    )

                if not 0 <= percentage <= 100:

                    raise ValueError(
                        "Invalid delay percentage."
                    )

            return {

                "city_performance": result,

                "order_limit": limit,

                "execution_steps": [

                    "Executed get_city_performance"
                ]
            }

        except Exception as error:

            return {

                "error": (

                    "City performance retrieval failed: "

                    f"{type(error).__name__}"
                )
            }

    # --------------------------------------------------------
    # NODE 2 - Execute ML prediction
    # --------------------------------------------------------

    def prediction_node(state):

        city = state["selected_city"]

        limit = state["order_limit"]

        try:

            result = prediction_tool(

                city=city,

                limit=limit
            )

            if isinstance(result, dict):

                return {

                    "error": result.get(

                        "message",

                        "Prediction information unavailable."
                    )
                }

            if not isinstance(result, list) or not result:

                return {

                    "error": (

                        f"No pending orders found in {city}."
                    )
                }

            # Validate prediction fields

            required_fields = {

                "order_id",

                "risk_percentage",

                "risk_level",

                "delivery_partner"
            }

            for order in result:

                if not isinstance(order, dict):

                    raise ValueError(
                        "Invalid prediction record."
                    )

                if not required_fields.issubset(order):

                    raise ValueError(
                        "Missing prediction fields."
                    )

                risk = float(
                    order["risk_percentage"]
                )

                if not 0 <= risk <= 100:

                    raise ValueError(
                        "Invalid risk percentage."
                    )

                if "customer_city" in order:

                    if order["customer_city"].casefold() != city.casefold():

                        raise ValueError(
                            "Unexpected city in prediction results."
                        )

            # Sort predictions by highest risk

            top_orders = sorted(

                result,

                key=lambda order: float(
                    order["risk_percentage"]
                ),

                reverse=True
            )[:limit]

            return {

                "top_risk_orders": top_orders,

                "execution_steps": [

                    *state.get("execution_steps", []),

                    f"Executed get_top_risk_orders for {city}"
                ]
            }

        except Exception as error:

            return {

                "error": (

                    "Prediction retrieval failed: "

                    f"{type(error).__name__}"
                )
            }

    # --------------------------------------------------------
    # REGISTER WORKFLOW NODES
    # --------------------------------------------------------

    graph.add_node(

        "fetch_city_data",

        city_node
    )

    graph.add_node(

        "select_worst_city",

        identify_worst_city
    )

    graph.add_node(

        "predict_risky_orders",

        prediction_node
    )

    graph.add_node(

        "generate_summary",

        generate_summary
    )

    graph.add_node(

        "handle_error",

        handle_error
    )

    # --------------------------------------------------------
    # STARTING POINT
    # --------------------------------------------------------

    graph.add_edge(

        START,

        "fetch_city_data"
    )

    # --------------------------------------------------------
    # CONDITIONAL EDGE 1
    # --------------------------------------------------------

    graph.add_conditional_edges(

        "fetch_city_data",

        check_status,

        {

            "continue": "select_worst_city",

            "error": "handle_error"
        }
    )

    # --------------------------------------------------------
    # CONDITIONAL EDGE 2
    # --------------------------------------------------------

    graph.add_conditional_edges(

        "select_worst_city",

        check_status,

        {

            "continue": "predict_risky_orders",

            "error": "handle_error"
        }
    )

    # --------------------------------------------------------
    # CONDITIONAL EDGE 3
    # --------------------------------------------------------

    graph.add_conditional_edges(

        "predict_risky_orders",

        check_status,

        {

            "continue": "generate_summary",

            "error": "handle_error"
        }
    )

    # --------------------------------------------------------
    # ENDING POINTS
    # --------------------------------------------------------

    graph.add_edge(

        "generate_summary",

        END
    )

    graph.add_edge(

        "handle_error",

        END
    )

    # Compile graph

    return graph.compile()


# ============================================================
# 8. REUSABLE MULTI-STEP FUNCTION
# ============================================================

def run_multi_step_workflow(limit=5):

    app = build_multi_step_graph()

    result = app.invoke(

        {

            "order_limit": limit,

            "execution_steps": []
        }
    )

    return result


# ============================================================
# 9. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 65)

    print("AGENTOPS - MULTI-STEP TOOL EXECUTION")

    print("=" * 65)

    print("\nBusiness Objective:")

    print(

        "Identify the worst performing city and retrieve "

        "its highest-risk pending orders."
    )

    app = build_multi_step_graph()

    initial_state = {

        "order_limit": 5,

        "execution_steps": []
    }

    final_state = {}

    print("\n" + "=" * 65)

    print("WORKFLOW EXECUTION")

    print("=" * 65)

    for update in app.stream(

        initial_state,

        stream_mode="updates"
    ):

        for node_name, fields in update.items():

            print(

                f"\n[COMPLETED] {node_name}"
            )

            if not fields:

                continue

            final_state.update(fields)

            if "city_performance" in fields:

                print(

                    "Cities analyzed:",

                    len(fields["city_performance"])
                )

            if "selected_city" in fields:

                print(

                    "Selected City:",

                    fields["selected_city"]
                )

                print(

                    "Delay Percentage:",

                    f"{fields['selected_city_delay']:.2f}%"
                )

            if "top_risk_orders" in fields:

                print(

                    "Orders retrieved:",

                    len(fields["top_risk_orders"])
                )

            if "error" in fields:

                print(

                    "Error:",

                    fields["error"]
                )

    print("\n" + "=" * 65)

    print("FINAL BUSINESS RESPONSE")

    print("=" * 65)

    print(

        final_state.get(

            "answer",

            "No response generated."
        )
    )

    print("\n" + "=" * 65)

    print("EXECUTION HISTORY")

    print("=" * 65)

    for index, step in enumerate(

        final_state.get("execution_steps", []),

        start=1
    ):

        print(f"{index}. {step}")

    if final_state.get("error"):

        print("\nWorkflow ended with an error.")

    else:

        print("\nMulti-step workflow completed successfully!")


# ============================================================
# 10. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()