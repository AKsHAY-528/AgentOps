# ============================================================
# AGENTOPS - DATABASE ANALYTICS APIs
# ============================================================

import logging

from fastapi import (
    APIRouter,
    HTTPException
)

from tools.database_tool import DATABASE_TOOLS

from api.schemas import (

    OverallPerformanceResponse,

    CityPerformanceResponse,

    PartnerPerformanceResponse,

    WeatherPerformanceResponse,

    WarehousePerformanceResponse,

    DelayedOrderValueResponse
)


# ============================================================
# 1. LOGGER
# ============================================================

logger = logging.getLogger(__name__)


# ============================================================
# 2. CREATE API ROUTER
# ============================================================

router = APIRouter(

    prefix="/analytics",

    tags=["Business Analytics"]
)


# ============================================================
# 3. EXECUTE DATABASE TOOL
# ============================================================

def execute_database_tool(tool_name):

    try:

        function = DATABASE_TOOLS[tool_name]

        result = function()

    except Exception as error:

        logger.exception(
            "Database tool failed: %s",
            tool_name
        )

        raise HTTPException(

            status_code=500,

            detail="Unable to retrieve database information."

        ) from error

    if not isinstance(result, list):

        raise HTTPException(

            status_code=500,

            detail="Unexpected database response."
        )

    if not result:

        raise HTTPException(

            status_code=404,

            detail="Requested information is unavailable."
        )

    return result


# ============================================================
# 4. OVERALL DELIVERY PERFORMANCE
# ============================================================

@router.get(

    "/overall",

    response_model=OverallPerformanceResponse,

    summary="Get overall delivery performance"
)

def get_overall_analytics():

    result = execute_database_tool(

        "get_overall_performance"
    )

    return result[0]


# ============================================================
# 5. CITY PERFORMANCE
# ============================================================

@router.get(

    "/cities",

    response_model=list[CityPerformanceResponse],

    summary="Get city-wise delivery performance"
)

def get_city_analytics():

    return execute_database_tool(

        "get_city_performance"
    )


# ============================================================
# 6. DELIVERY PARTNER PERFORMANCE
# ============================================================

@router.get(

    "/partners",

    response_model=list[PartnerPerformanceResponse],

    summary="Get delivery partner performance"
)

def get_partner_analytics():

    return execute_database_tool(

        "get_partner_performance"
    )


# ============================================================
# 7. WEATHER PERFORMANCE
# ============================================================

@router.get(

    "/weather",

    response_model=list[WeatherPerformanceResponse],

    summary="Analyze weather-related delivery delays"
)

def get_weather_analytics():

    return execute_database_tool(

        "get_weather_performance"
    )


# ============================================================
# 8. WAREHOUSE PERFORMANCE
# ============================================================

@router.get(

    "/warehouse",

    response_model=list[WarehousePerformanceResponse],

    summary="Analyze warehouse utilization"
)

def get_warehouse_analytics():

    return execute_database_tool(

        "get_warehouse_performance"
    )


# ============================================================
# 9. DELAYED ORDER VALUE
# ============================================================

@router.get(

    "/delayed-value",

    response_model=DelayedOrderValueResponse,

    summary="Get delayed order value in INR"
)

def get_delayed_value():

    result = execute_database_tool(

        "get_delayed_order_value"
    )

    return result[0]


# ============================================================
# 10. PENDING ORDERS
# ============================================================

@router.get(

    "/pending",

    response_model=dict,

    summary="Get pending order information"
)

def get_pending_analytics():

    result = execute_database_tool(

        "get_pending_orders"
    )

    return result[0]