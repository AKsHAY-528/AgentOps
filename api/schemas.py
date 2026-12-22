# ============================================================
# AGENTOPS - API RESPONSE SCHEMAS
# ============================================================

from pydantic import (
    BaseModel,
    Field
)

from typing import Literal


# ============================================================
# 1. HEALTH CHECK RESPONSE
# ============================================================

class HealthResponse(BaseModel):

    status: str

    application: str

    version: str


# ============================================================
# 2. OVERALL PERFORMANCE
# ============================================================

class OverallPerformanceResponse(BaseModel):

    total_delivered: int = Field(ge=0)

    delayed_orders: int = Field(ge=0)

    delay_percentage: float = Field(
        ge=0,
        le=100
    )


# ============================================================
# 3. CITY PERFORMANCE
# ============================================================

class CityPerformanceResponse(BaseModel):

    customer_city: str

    total_orders: int = Field(ge=0)

    delayed_orders: int = Field(ge=0)

    delay_percentage: float = Field(
        ge=0,
        le=100
    )


# ============================================================
# 4. DELIVERY PARTNER PERFORMANCE
# ============================================================

class PartnerPerformanceResponse(BaseModel):

    delivery_partner: str

    total_orders: int = Field(ge=0)

    delayed_orders: int = Field(ge=0)

    delay_percentage: float = Field(
        ge=0,
        le=100
    )


# ============================================================
# 5. WEATHER PERFORMANCE
# ============================================================

class WeatherPerformanceResponse(BaseModel):

    weather_condition: str

    total_orders: int = Field(ge=0)

    delayed_orders: int = Field(ge=0)

    delay_percentage: float = Field(
        ge=0,
        le=100
    )


# ============================================================
# 6. WAREHOUSE PERFORMANCE
# ============================================================

class WarehousePerformanceResponse(BaseModel):

    load_category: str

    total_orders: int = Field(ge=0)

    delayed_orders: int = Field(ge=0)

    delay_percentage: float = Field(
        ge=0,
        le=100
    )


# ============================================================
# 7. DELAYED ORDER VALUE
# ============================================================

class DelayedOrderValueResponse(BaseModel):

    delayed_orders: int = Field(ge=0)

    total_order_value: float = Field(ge=0)

    average_order_value: float = Field(ge=0)


# ============================================================
# 8. ML RISK SUMMARY
# ============================================================

class RiskSummaryResponse(BaseModel):

    total_pending_orders: int = Field(ge=0)

    high_risk_orders: int = Field(ge=0)

    medium_risk_orders: int = Field(ge=0)

    low_risk_orders: int = Field(ge=0)

    total_flagged_orders: int = Field(ge=0)

    flagged_order_percentage: float = Field(
        ge=0,
        le=100
    )

    average_risk_percentage: float = Field(
        ge=0,
        le=100
    )

    flagged_order_value: float = Field(ge=0)

    high_risk_order_value: float = Field(ge=0)


# ============================================================
# 9. INDIVIDUAL ORDER PREDICTION
# ============================================================

class OrderRiskResponse(BaseModel):

    order_id: str

    customer_city: str | None = None

    delivery_partner: str | None = None

    order_value: float | None = None

    weather_condition: str | None = None

    warehouse_load: float | None = None

    traffic_level: str | None = None

    distance_km: float | None = None

    risk_percentage: float = Field(
        ge=0,
        le=100
    )

    risk_level: Literal[
        "High",
        "Medium",
        "Low"
    ]

    recommended_action: str


# ============================================================
# 10. CITY RISK SUMMARY
# ============================================================

class CityRiskResponse(RiskSummaryResponse):

    city: str