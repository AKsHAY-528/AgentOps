# ============================================================
# AGENTOPS - LANGGRAPH WITH CONVERSATION MEMORY
# ============================================================

from typing import TypedDict

from uuid import uuid4

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from langgraph.checkpoint.memory import (
    InMemorySaver
)

from agents.base_graph import (
    build_graph as build_base_graph
)

from agents.multi_step import (
    run_multi_step_workflow,
    fetch_risky_orders
)

from agents.memory_router import (
    memory_route,
    classify_memory_intent
)


# ============================================================
# 1. CONVERSATION STATE
# ============================================================

class ConversationState(TypedDict, total=False):

    question: str

    intent: str

    route: str

    routing_method: str

    selected_city: str | None

    selected_city_delay: float | None

    order_limit: int

    top_risk_orders: list[dict]

    conversation_history: list[dict]

    answer: str

    error: str | None


# ============================================================
# 2. PRESERVE PREVIOUS GRAPH INTERFACE
# ============================================================

def build_graph(*args, **kwargs):

    return build_base_graph(
        *args,
        **kwargs
    )


# ============================================================
# 3. GENERATE ORDER SUMMARY
# ============================================================

def format_orders(city, orders):

    if not isinstance(orders, list) or not orders:

        return (

            f"No pending orders available in {city}."
        )

    lines = [

        f"TOP {len(orders)} RISKY ORDERS IN {city.upper()}",

        ""
    ]

    for index, order in enumerate(
        orders,
        start=1
    ):

        lines.append(

            f"{index}. {order['order_id']} | "

            f"Risk: {float(order['risk_percentage']):.2f}% | "

            f"Level: {order['risk_level']} | "

            f"Partner: {order['delivery_partner']}"
        )

    high_count = sum(

        order["risk_level"] == "High"

        for order in orders
    )

    medium_count = sum(

        order["risk_level"] == "Medium"

        for order in orders
    )

    low_count = sum(

        order["risk_level"] == "Low"

        for order in orders
    )

    lines.extend([

        "",

        "OPERATIONAL RECOMMENDATIONS",

        ""
    ])

    if high_count > 0:

        lines.append(

            f"Prioritize manual review of "

            f"{high_count} high-risk orders."

        )

    else:

        lines.append(

            "No high-risk orders were identified "
            "in this list."
        )

    if medium_count > 0:

        lines.append(

            f"Monitor {medium_count} medium-risk orders."

        )

    if low_count > 0:

        lines.append(

            f"Process {low_count} low-risk orders normally."

        )

    lines.extend([

        "",

        "Risk scores are predictions. "
        "Actual delivery outcomes remain unknown."
    ])

    return "\n".join(lines)


# ============================================================
# 4. DISPLAY MEMORY NODE
# ============================================================

def show_memory(state):

    city = state.get("selected_city")

    delay = state.get("selected_city_delay")

    history = state.get(
        "conversation_history",
        []
    )

    lines = [

        "CURRENT CONVERSATION MEMORY",

        "",

        f"Selected City: {city or 'None'}",

        f"Stored Conversations: {len(history)}"
    ]

    if delay is not None:

        lines.append(

            f"Historical Delay Rate: {delay:.2f}%"
        )

    if history:

        lines.append("\nRecent Questions:")

        for index, item in enumerate(

            history[-5:],

            start=1
        ):

            lines.append(

                f"{index}. {item['question']}"
            )

    return {

        "answer": "\n".join(lines)
    }


# ============================================================
# 5. RESET MEMORY NODE
# ============================================================

def reset_memory(state):

    return {

        "selected_city": None,

        "selected_city_delay": None,

        "top_risk_orders": [],

        "conversation_history": [],

        "order_limit": 5,

        "error": None,

        "answer": "Current conversation context cleared."
    }


# ============================================================
# 6. FOLLOW-UP DELAY NODE
# ============================================================

def follow_up_delay_node(state):

    city = state.get(
        "selected_city"
    )

    delay = state.get(
        "selected_city_delay"
    )

    if not city or delay is None:

        return {

            "answer": (

                "No previous city is available. "

                "Please identify a city first."
            )
        }

    return {

        "answer": (

            f"{city} recorded a historical "

            f"delivery delay rate of {delay:.2f}%."
        )
    }


# ============================================================
# 7. SAVE CONVERSATION HISTORY
# ============================================================

def save_history(state):

    history = list(

        state.get(
            "conversation_history",
            []
        )
    )

    history.append({

        "question": state["question"],

        "intent": state.get("intent"),

        "answer": state.get("answer", "")
    })

    # Retain the latest 10 conversation turns

    return {

        "conversation_history": history[-10:]
    }


# ============================================================
# 8. ROUTING DESTINATION
# ============================================================

def select_destination(state):

    if state["route"] == "stop":

        return END

    return state["route"]


# ============================================================
# 9. BUILD MEMORY-ENABLED WORKFLOW
# ============================================================

def build_memory_graph(

    classifier=classify_memory_intent,

    multi_step=run_multi_step_workflow,

    prediction_tool=fetch_risky_orders,

    base_app=None,

    checkpointer=None

):

    if base_app is None:

        base_app = build_base_graph()

    if checkpointer is None:

        checkpointer = InMemorySaver()

    graph = StateGraph(
        ConversationState
    )

    # --------------------------------------------------------
    # Router node
    # --------------------------------------------------------

    def router_node(state):

        result = memory_route(

            state,

            classifier=classifier
        )

        return {

            "answer": "",

            "error": None,

            **result
        }

    # --------------------------------------------------------
    # Multi-step workflow node
    # --------------------------------------------------------

    def multi_step_node(state):

        limit = state.get(
            "order_limit",
            5
        )

        result = multi_step(
            limit=limit
        )

        if result.get("error"):

            return {

                "error": result["error"],

                "selected_city": None,

                "selected_city_delay": None,

                "top_risk_orders": [],

                "answer": result.get(

                    "answer",

                    "Unable to complete analysis."
                )
            }

        city = result["selected_city"]

        delay = float(
            result["selected_city_delay"]
        )

        orders = result["top_risk_orders"]

        summary = format_orders(

            city,

            orders
        )

        answer = (

            "HISTORICAL CITY ANALYSIS\n\n"

            f"Worst performing city: {city}\n"

            f"Historical delay rate: {delay:.2f}%\n\n"

            f"{summary}"
        )

        return {

            "selected_city": city,

            "selected_city_delay": delay,

            "top_risk_orders": orders,

            "answer": answer
        }

    # --------------------------------------------------------
    # Follow-up order prediction node
    # --------------------------------------------------------

    def follow_up_orders_node(state):

        city = state.get(
            "selected_city"
        )

        if not city:

            return {

                "answer": (

                    "No previous city is available. "

                    "Please identify a city first."
                )
            }

        limit = state.get(
            "order_limit",
            5
        )

        orders = prediction_tool(

            city=city,

            limit=limit
        )

        if not isinstance(orders, list) or not orders:

            return {

                "top_risk_orders": [],

                "answer": (

                    f"No pending orders found in {city}."
                )
            }

        orders = sorted(

            orders,

            key=lambda row: float(
                row["risk_percentage"]
            ),

            reverse=True

        )[:limit]

        return {

            "top_risk_orders": orders,

            "answer": format_orders(
                city,
                orders
            )
        }

    # --------------------------------------------------------
    # Existing AgentOps workflow
    # --------------------------------------------------------

    def base_workflow_node(state):

        result = base_app.invoke({

            "question": state["question"]
        })

        # Clear previous city context when switching topics

        return {

            "answer": result.get(

                "answer",

                "No response generated."
            ),

            "selected_city": None,

            "selected_city_delay": None,

            "top_risk_orders": []
        }

    # --------------------------------------------------------
    # Register all nodes
    # --------------------------------------------------------

    graph.add_node(
        "memory_router",
        router_node
    )

    graph.add_node(
        "multi_step",
        multi_step_node
    )

    graph.add_node(
        "follow_up_orders",
        follow_up_orders_node
    )

    graph.add_node(
        "follow_up_delay",
        follow_up_delay_node
    )

    graph.add_node(
        "base_workflow",
        base_workflow_node
    )

    graph.add_node(
        "show_memory",
        show_memory
    )

    graph.add_node(
        "reset_memory",
        reset_memory
    )

    graph.add_node(
        "save_history",
        save_history
    )

    # --------------------------------------------------------
    # Starting point
    # --------------------------------------------------------

    graph.add_edge(

        START,

        "memory_router"
    )

    # --------------------------------------------------------
    # Conditional routing
    # --------------------------------------------------------

    graph.add_conditional_edges(

        "memory_router",

        select_destination,

        [

            "multi_step",

            "follow_up_orders",

            "follow_up_delay",

            "base_workflow",

            "show_memory",

            "reset_memory",

            END
        ]
    )

    # --------------------------------------------------------
    # Save history after business operations
    # --------------------------------------------------------

    business_nodes = [

        "multi_step",

        "follow_up_orders",

        "follow_up_delay",

        "base_workflow"
    ]

    for node in business_nodes:

        graph.add_edge(

            node,

            "save_history"
        )

    # --------------------------------------------------------
    # Ending points
    # --------------------------------------------------------

    graph.add_edge(
        "save_history",
        END
    )

    graph.add_edge(
        "show_memory",
        END
    )

    graph.add_edge(
        "reset_memory",
        END
    )

    return graph.compile(

        checkpointer=checkpointer
    )


# ============================================================
# 10. CREATE CONVERSATION CONFIGURATION
# ============================================================

def create_session_config():

    return {

        "configurable": {

            "thread_id": str(uuid4())
        }
    }


# ============================================================
# 11. REUSABLE WORKFLOW FUNCTION
# ============================================================

def run_workflow(

    question,

    app=None,

    config=None

):

    if app is None:

        app = build_memory_graph()

    if config is None:

        config = create_session_config()

    return app.invoke(

        {
            "question": question
        },

        config=config
    )


# ============================================================
# 12. INTERACTIVE APPLICATION
# ============================================================

def main():

    app = build_memory_graph()

    config = create_session_config()

    print("=" * 65)

    print("AGENTOPS - MEMORY ENABLED AI AGENT")

    print("=" * 65)

    print(

        "\nSession ID:",

        config["configurable"]["thread_id"]
    )

    print("\nAvailable Commands:")

    print("/compare - Compare historical and predicted risk")

    print("/memory  - Display conversation context")

    print("/reset   - Clear current context")

    print("/new     - Start a new conversation")

    print("exit     - Close application")

    while True:

        try:

            question = input(
                "\nYou: "
            ).strip()

            if question.casefold() in {

                "exit",

                "quit"
            }:

                print("\nAgentOps session ended.")

                break

            if question.casefold() == "/new":

                config = create_session_config()

                print("\nNew conversation started.")

                print(

                    "Session ID:",

                    config["configurable"]["thread_id"]
                )

                continue

            print("\n" + "-" * 65)

            print("WORKFLOW EXECUTION")

            print("-" * 65)

            for update in app.stream(

                {
                    "question": question
                },

                config=config,

                stream_mode="updates"
            ):

                for node, fields in update.items():

                    print(

                        f"\n[COMPLETED] {node}"
                    )

                    if not fields:

                        continue

                    if node == "memory_router":

                        print(

                            "[INTENT]",

                            fields.get("intent")
                        )

                        print(

                            "[ROUTE]",

                            fields.get("route")
                        )

                        print(

                            "[METHOD]",

                            fields.get("routing_method")
                        )

                    if fields.get("answer"):

                        print("\nAgentOps:\n")

                        print(fields["answer"])

        except (KeyboardInterrupt, EOFError):

            print("\nSession stopped.")

            break

        except Exception as error:

            print(

                f"\n[ERROR] {type(error).__name__}"
            )

            print(

                "Unable to complete this request."
            )


# ============================================================
# 13. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()