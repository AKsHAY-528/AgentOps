import time

from google import genai
from google.genai import types

from app.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_gemini_config
)


# ============================================================
# 1. CLIENT CONFIGURATION
# ============================================================

REQUEST_TIMEOUT_MS = 15000
MAX_ATTEMPTS = 1


# ============================================================
# 2. CREATE GEMINI CLIENT
# ============================================================

def create_client():

    validate_gemini_config()

    client = genai.Client(
        api_key=GEMINI_API_KEY,

        http_options=types.HttpOptions(
            timeout=REQUEST_TIMEOUT_MS,

            retry_options=types.HttpRetryOptions(
                attempts=MAX_ATTEMPTS
            )
        )
    )

    return client


# ============================================================
# 3. GENERATE LLM RESPONSE
# ============================================================

def generate_response(prompt):

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    client = create_client()

    try:

        response = client.interactions.create(
            model=GEMINI_MODEL,
            input=prompt
        )

        if not response.output_text:

            raise RuntimeError(
                "Gemini returned an empty response."
            )

        return response.output_text

    finally:

        client.close()


# ============================================================
# 4. ERROR DIAGNOSTICS
# ============================================================

def display_error(error):

    status_code = (
        getattr(error, "status_code", None)
        or getattr(error, "code", None)
        or "Unavailable"
    )

    message = str(error)

    if GEMINI_API_KEY:

        message = message.replace(
            GEMINI_API_KEY,
            "[REDACTED]"
        )

    print("\nGemini integration failed.")

    print("Error Type:", type(error).__name__)

    print("Status Code:", status_code)

    print("Error Message:", message[:1000])


# ============================================================
# 5. TEST GEMINI CONNECTION
# ============================================================

def main():

    print("=" * 60)
    print("AGENTOPS - GEMINI LLM INTEGRATION")
    print("=" * 60)

    print("\nModel:", GEMINI_MODEL)

    print(
        "Request Timeout:",
        REQUEST_TIMEOUT_MS / 1000,
        "seconds"
    )

    print("Maximum Attempts:", MAX_ATTEMPTS)

    prompt = """
    You are an AI business operations assistant
    working for an e-commerce company.

    The following information comes from a
    synthetic machine learning prediction system.

    Total pending orders: 1000
    High-risk orders: 32
    Medium-risk orders: 481
    Low-risk orders: 487
    High-risk order value: INR 1136597

    Provide a concise business summary.

    Include:
    1. Key observations
    2. Operational risks
    3. Recommended actions

    Use only the provided information.
    Do not invent additional statistics.
    Do not describe order value as financial loss.
    Keep the response under 120 words.
    """

    start_time = time.perf_counter()

    try:

        print("\nSending request to Gemini...", flush=True)

        result = generate_response(prompt)

        print("\nAI Generated Response:\n")

        print(result)

        print("\nGemini integration successful!")

    except Exception as error:

        display_error(error)

    finally:

        elapsed_time = time.perf_counter() - start_time

        print(
            f"\nExecution Time: {elapsed_time:.2f} seconds"
        )


# ============================================================
# 6. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()