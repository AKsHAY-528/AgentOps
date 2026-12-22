# ============================================================
# AGENTOPS - INTELLIGENT LANGGRAPH ORCHESTRATION
# ============================================================

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from agents.state import AgentState

from agents.router import (
    route_question,
    classify_with_gemini
)


# ============================================================
# 1. HISTORICAL DATABASE INFORMATION
# ============================================================

def load_history():

    from tools.database_tool import DATABASE_TOOLS

    result = DATABASE_TOOLS[
        "get_overall_performance"
    ]()

    if not result:

        raise ValueError(
            "Historical information unavailable."
        )

    return result[0]


# ============================================================
# 2. MACHINE LEARNING INFORMATION
# ============================================================

def load_risk():

    from tools.prediction_tool import (
        get_risk_summary
    )

    return get_risk_summary()


# ============================================================
# 3. EXISTING GEMINI TOOL AGENT
# ============================================================

def ask_agent(question):

    from agents.tool_agent import run_agent

    return run_agent(question)


# ============================================================
# 4. CONDITIONAL ROUTING
# ============================================================

def destinations(state):

    selected_route = state["route"]

    if selected_route == "compare":

        return [

            "history",

            "risk"
        ]

    if selected_route == "stop":

        return END

    return selected_route


# ============================================================
# 5. COMBINED SQL AND ML SUMMARY
# ============================================================

def summarize(state):

    history = state["historical"]

    risk = state["risk"]

    delivered = history["total_delivered"]

    delayed = history["delayed_orders"]

    pending = risk["total_pending_orders"]

    flagged = risk["total_flagged_orders"]

    def rate(count, total):

        if total == 0:

            return "N/A"

        return f"{count / total:.2%}"

    historical_rate = rate(
        delayed,
        delivered
    )

    flagged_rate = rate(
        flagged,
        pending
    )

    answer = (

        "OVERALL BUSINESS COMPARISON\n\n"

        f"Historical delays: "
        f"{delayed:,}/{delivered:,} "
        f"({historical_rate})\n"

        f"Pending orders flagged: "
        f"{flagged:,}/{pending:,} "
        f"({flagged_rate})\n\n"

        "Historical delays represent observed outcomes.\n"

        "Flagged orders represent predicted risk "
        "and require further review.\n"

        "Actual delivery outcomes remain unknown."
    )

    return {

        "answer": answer
    }


# ============================================================
# 6. BUILD INTELLIGENT WORKFLOW
# ============================================================

def build_graph(

    history=load_history,

    risk=load_risk,

    agent=ask_agent,

    classifier=classify_with_gemini

):

    graph = StateGraph(AgentState)

    # --------------------------------------------------------
    # Router node
    # --------------------------------------------------------

    def router_node(state):

        return route_question(

            state,

            classifier=classifier
        )

    graph.add_node(

        "route",

        router_node
    )

    # --------------------------------------------------------
    # Historical data node
    # --------------------------------------------------------

    def history_node(state):

        return {

            "historical": history()
        }

    graph.add_node(

        "history",

        history_node
    )

    # --------------------------------------------------------
    # Prediction data node
    # --------------------------------------------------------

    def risk_node(state):

        return {

            "risk": risk()
        }

    graph.add_node(

        "risk",

        risk_node
    )

    # --------------------------------------------------------
    # Summary node
    # --------------------------------------------------------

    graph.add_node(

        "summarize",

        summarize
    )

    # --------------------------------------------------------
    # Shared Gemini execution function
    # --------------------------------------------------------

    def execute_agent(state):

        response = agent(
            state["question"]
        )

        return {

            "answer": response
        }

    # --------------------------------------------------------
    # Register intent-specific nodes
    # --------------------------------------------------------

    agent_nodes = [

        "historical_agent",

        "prediction_agent",

        "report_agent",

        "email_agent",

        "general_agent"
    ]

    for node_name in agent_nodes:

        graph.add_node(

            node_name,

            execute_agent
        )

    # --------------------------------------------------------
    # Starting point
    # --------------------------------------------------------

    graph.add_edge(

        START,

        "route"
    )

    # --------------------------------------------------------
    # Register conditional routes
    # --------------------------------------------------------

    graph.add_conditional_edges(

        "route",

        destinations,

        [

            "history",

            "risk",

            "historical_agent",

            "prediction_agent",

            "report_agent",

            "email_agent",

            "general_agent",

            END
        ]
    )

    # --------------------------------------------------------
    # Parallel execution synchronization
    # --------------------------------------------------------

    graph.add_edge(

        [
            "history",
            "risk"
        ],

        "summarize"
    )

    # --------------------------------------------------------
    # Ending points
    # --------------------------------------------------------

    graph.add_edge(

        "summarize",

        END
    )

    for node_name in agent_nodes:

        graph.add_edge(

            node_name,

            END
        )

    # --------------------------------------------------------
    # Compile graph
    # --------------------------------------------------------

    return graph.compile()


# ============================================================
# 7. EXECUTE A SINGLE WORKFLOW
# ============================================================

def run_workflow(question):

    app = build_graph()

    result = app.invoke(

        {
            "question": question
        }
    )

    return result


# ============================================================
# 8. INTERACTIVE APPLICATION
# ============================================================

def main():

    app = build_graph()

    print("=" * 65)

    print("AGENTOPS - INTELLIGENT LANGGRAPH AGENT")

    print("=" * 65)

    print("\nIntelligent intent routing enabled.")

    print("Parallel SQL and ML execution enabled.")

    print("Type 'exit' or 'quit' to stop.")

    while True:

        try:

            question = input(
                "\nYou: "
            ).strip()

            if question.casefold() in [
                "exit",
                "quit"
            ]:

                print("\nAgentOps session ended.")

                break

            print("\n" + "=" * 65)

            print("WORKFLOW EXECUTION")

            print("=" * 65)

            for update in app.stream(

                {
                    "question": question
                },

                stream_mode="updates"
            ):

                for name, fields in update.items():

                    print(
                        f"\n[COMPLETED] {name}"
                    )

                    if not fields:

                        continue

                    # Display routing information

                    if name == "route":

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

                        if "error" in fields:

                            print(

                                "[ROUTER ERROR]",

                                fields["error"]
                            )

                    # Display final response

                    if "answer" in fields:

                        print("\nAgentOps:\n")

                        print(
                            fields["answer"]
                        )

        except KeyboardInterrupt:

            print("\nSession stopped.")

            break

        except EOFError:

            break

        except Exception as error:

            print(

                f"\n[ERROR] {type(error).__name__}"
            )

            print(

                "Check the last completed workflow node."
            )


# ============================================================
# 9. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()