import os

from pathlib import Path

from dotenv import load_dotenv


# Project root directory

BASE_DIR = Path(__file__).resolve().parent.parent


# Load environment variables

ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH)


# Gemini configuration

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-helium"
)


# Project directories

DATABASE_PATH = BASE_DIR / "database" / "agentops.db"

MODELS_DIR = BASE_DIR / "models"

REPORTS_DIR = BASE_DIR / "reports"


# Application information

APP_NAME = "AgentOps"

APP_VERSION = "1.0.0"


# Validate Gemini configuration

def validate_gemini_config():

    if not GEMINI_API_KEY:

        raise ValueError(
            "GEMINI_API_KEY is missing from .env"
        )

    if not GEMINI_MODEL:

        raise ValueError(
            "GEMINI_MODEL is missing from .env"
        )


if __name__ == "__main__":

    validate_gemini_config()

    print("Configuration loaded successfully!")

    print("Application:", APP_NAME)

    print("Version:", APP_VERSION)

    print("Gemini Model:", GEMINI_MODEL)

    print("API Key Loaded:", bool(GEMINI_API_KEY))

    print("Database Available:", DATABASE_PATH.exists())

    