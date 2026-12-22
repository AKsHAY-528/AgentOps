# ============================================================
# AGENTOPS - MACHINE LEARNING PREDICTION APIs
# ============================================================

import logging

from fastapi import (

    APIRouter,

    HTTPException,

    Query,

    Path
)

from tools.prediction_tool import (

    get_risk_summary,

    get_top_risk_orders,

    get_order_prediction,

    get_city_risk_summary
)

from api.schemas import (

    RiskSummaryResponse,

    OrderRiskResponse,

    CityRiskResponse
)


# ============================================================
# 1. LOGGER
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# 2. CREATE PREDICTION ROUTER
# ============================================================

router = APIRouter(

    prefix="/predictions",

    tags=["Machine Learning Predictions"]
)


# ============================================================
# 3. SAFE PREDICTION EXECUTION
# ============================================================

def execute_prediction(function, **kwargs):

    try:

        return function(**kwargs)

    except Exception as error:

        logger.exception(

            "Prediction tool failed: %s",

            getattr(
                function,
                "__name__",
                "prediction"
            )
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to execute the prediction pipeline."

        ) from error


# ============================================================
# 4. OVERALL RISK SUMMARY
# ============================================================

@router.get(

    "/summary",

    response_model=RiskSummaryResponse,

    summary="Get overall ML prediction summary"
)

def prediction_summary():

    result = execute_prediction(

        get_risk_summary
    )

    if not result or "message" in result:

        raise HTTPException(

            status_code=404,

            detail="No prediction information available."
        )

    return result


# ============================================================
# 5. TOP RISKY ORDERS
# ============================================================

@router.get(

    "/top",

    response_model=list[OrderRiskResponse],

    response_model_exclude_none=True,

    summary="Get highest-risk pending orders"
)

def top_risky_orders(

    limit: int = Query(

        default=5,

        ge=1,

        le=20,

        description="Number of orders to retrieve"
    ),

    city: str | None = Query(

        default=None,

        min_length=1,

        max_length=80,

        description="Optional customer city"
    )
):

    if city is not None:

        city = city.strip()

        if not city:

            raise HTTPException(

                status_code=422,

                detail="City cannot be empty."
            )

    result = execute_prediction(

        get_top_risk_orders,

        limit=limit,

        city=city
    )

    if isinstance(result, dict) and "message" in result:

        return []

    if not isinstance(result, list):

        raise HTTPException(

            status_code=500,

            detail="Unexpected prediction response."
        )

    return result


# ============================================================
# 6. INDIVIDUAL ORDER PREDICTION
# ============================================================

@router.get(

    "/order/{order_id}",

    response_model=OrderRiskResponse,

    response_model_exclude_none=True,

    summary="Predict risk for a pending order"
)

def individual_order_prediction(

    order_id: str = Path(

        min_length=3,

        max_length=30,

        description="Example: ORD09597"
    )
):

    order_id = order_id.strip().upper()

    if not order_id:

        raise HTTPException(

            status_code=422,

            detail="Order ID cannot be empty."
        )

    result = execute_prediction(

        get_order_prediction,

        order_id=order_id
    )

    if not result or "message" in result:

        raise HTTPException(

            status_code=404,

            detail="Pending order not found."
        )

    return result


# ============================================================
# 7. CITY-SPECIFIC RISK SUMMARY
# ============================================================

@router.get(

    "/city/{city}",

    response_model=CityRiskResponse,

    summary="Get predicted risk for a specific city"
)

def city_risk_prediction(

    city: str = Path(

        min_length=1,

        max_length=80,

        description="Example: Bengaluru"
    )
):

    city = city.strip()

    if not city:

        raise HTTPException(

            status_code=422,

            detail="City cannot be empty."
        )

    result = execute_prediction(

        get_city_risk_summary,

        city=city
    )

    if not result or "message" in result:

        raise HTTPException(

            status_code=404,

            detail="No pending orders found for this city."
        )

    return {

        **result,

        "city": result.get(
            "city",
            city
        )
    }