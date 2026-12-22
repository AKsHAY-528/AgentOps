# ============================================================
# AGENTOPS - LANGGRAPH SHARED STATE
# ============================================================

from typing import TypedDict


# ============================================================
# 1. AGENT STATE
# ============================================================

class AgentState(TypedDict, total=False):

    # --------------------------------------------------------
    # User information
    # --------------------------------------------------------

    question: str

    intent: str

    route: str

    routing_method: str

    # --------------------------------------------------------
    # Historical SQL analytics
    # --------------------------------------------------------

    historical: dict

    city_performance: list[dict]

    partner_performance: list[dict]

    # --------------------------------------------------------
    # Machine learning predictions
    # --------------------------------------------------------

    risk: dict

    top_risk_orders: list[dict]

    # --------------------------------------------------------
    # Multi-step execution information
    # --------------------------------------------------------

    selected_city: str

    selected_city_delay: float

    selected_partner: str

    order_limit: int

    execution_steps: list[str]

    # --------------------------------------------------------
    # Final response
    # --------------------------------------------------------

    answer: str

    # --------------------------------------------------------
    # Error handling
    # --------------------------------------------------------

    error: str