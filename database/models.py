from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Date,
    CheckConstraint,
    inspect
)

from sqlalchemy.orm import DeclarativeBase

from database.connection import engine


# Base class for database models
class Base(DeclarativeBase):
    pass


# Orders table
class Order(Base):

    __tablename__ = "orders"

    # Primary key
    order_id = Column(
        String(20),
        primary_key=True
    )

    # Customer information
    customer_city = Column(
        String(50),
        nullable=False,
        index=True
    )

    product_category = Column(
        String(50),
        nullable=False
    )

    order_value = Column(
        Float,
        nullable=False
    )

    payment_method = Column(
        String(30),
        nullable=False
    )

    # Delivery information
    delivery_partner = Column(
        String(50),
        nullable=False
    )

    distance_km = Column(
        Integer,
        nullable=False
    )

    warehouse_load = Column(
        Integer,
        nullable=False
    )

    weather_condition = Column(
        String(30),
        nullable=False
    )

    traffic_level = Column(
        String(20),
        nullable=False
    )

    promised_delivery_days = Column(
        Integer,
        nullable=False
    )

    # Order details
    order_date = Column(
        Date,
        nullable=False,
        index=True
    )

    order_status = Column(
        String(20),
        nullable=False,
        index=True
    )

    # Delivery outcomes
    actual_delivery_days = Column(
        Integer,
        nullable=True
    )

    delay_reason = Column(
        String(100),
        nullable=True
    )

    is_delayed = Column(
        Integer,
        nullable=True
    )

    # Data integrity constraints
    __table_args__ = (
        CheckConstraint(
            "warehouse_load BETWEEN 0 AND 100",
            name="valid_warehouse_load"
        ),

        CheckConstraint(
            "order_value >= 0",
            name="valid_order_value"
        ),

        CheckConstraint(
            "is_delayed IN (0, 1)",
            name="valid_delay_label"
        ),

        CheckConstraint(
            "order_status IN ('Delivered', 'Pending')",
            name="valid_order_status"
        ),
    )


# Create database tables
def create_tables():

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


# Verify database schema
def verify_tables():

    inspector = inspect(engine)

    tables = inspector.get_table_names()

    print("\nAvailable Tables:", tables)

    columns = inspector.get_columns("orders")

    print("\nTotal Columns:", len(columns))

    print("\nTable Structure:")

    for column in columns:
        print(
            column["name"],
            "-",
            column["type"]
        )


if __name__ == "__main__":

    create_tables()

    verify_tables()