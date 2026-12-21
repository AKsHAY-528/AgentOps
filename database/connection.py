from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker


# Database directory
BASE_DIR = Path(__file__).resolve().parent

# Database file location
DATABASE_PATH = BASE_DIR / "agentops.db"

# Database connection URL
DATABASE_URL = URL.create(
    drivername="sqlite",
    database=str(DATABASE_PATH)
)

# Create database engine
engine = create_engine(
    DATABASE_URL,
    echo=False
)

# Create session factory
SessionLocal = sessionmaker(bind=engine)


# Test database connection
def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT 1")
        )

        print("Database connected successfully!")

        print("Database Path:", DATABASE_PATH)

        print("Test Query Result:", result.scalar_one())


if __name__ == "__main__":
    test_connection()