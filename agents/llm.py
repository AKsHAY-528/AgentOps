from google import genai

from app.config import (
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_gemini_config
)


# Create Gemini client

def create_client():

    validate_gemini_config()

    client = genai.Client(
        api_key=GEMINI_API_KEY
    )

    return client


# Generate LLM response

def generate_response(prompt):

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


# Test LLM connection

def main():

    print("=" * 60)

    print("AGENTOPS - GEMINI LLM INTEGRATION")

    print("=" * 60)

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

    try:

        result = generate_response(prompt)

        print("\nAI Generated Response:\n")

        print(result)

        print("\nGemini integration successful!")

    except Exception as error:

        print("\nGemini integration failed.")

        print("Error Type:", type(error).__name__)

        print(
            "Status Code:",
            getattr(error, "code", "Unavailable")
        )


if __name__ == "__main__":

    main()