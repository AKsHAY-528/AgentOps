# ============================================================
# AGENTOPS - AUTOMATED SCREENSHOT GENERATION
# ============================================================

from pathlib import Path

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)


# ============================================================
# 1. CONFIGURATION
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

SCREENSHOT_DIR = ROOT_DIR / "docs" / "screenshots"

APP_URL = "http://127.0.0.1:8502"

SWAGGER_URL = "http://127.0.0.1:8000/docs"

SCREENSHOT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

captured = []

failed = []


# ============================================================
# 2. NAVIGATION HELPER
# ============================================================

def click_text(page, label):

    page.get_by_text(
        label,
        exact=True
    ).first.click()

    page.wait_for_timeout(700)


# ============================================================
# 3. SCREENSHOT FUNCTION
# ============================================================

def capture(page, name, marker, height=1250):

    print(f"\nCapturing: {name}")

    page.get_by_text(
        marker,
        exact=True
    ).first.wait_for(
        state="visible",
        timeout=20000
    )

    page.set_viewport_size({

        "width": 1440,

        "height": height

    })

    page.wait_for_timeout(1200)

    page.mouse.move(2, 2)

    page.keyboard.press("Control+Home")

    page.wait_for_timeout(500)

    output_path = SCREENSHOT_DIR / f"{name}.png"

    page.screenshot(

        path=str(output_path),

        full_page=False

    )

    captured.append(name)

    print(f"[SAVED] {output_path.name}")


# ============================================================
# 4. HOMEPAGE
# ============================================================

def capture_homepage(page):

    page.goto(
        APP_URL,
        wait_until="domcontentloaded"
    )

    page.locator(".van").wait_for(
        state="visible",
        timeout=30000
    )

    page.wait_for_timeout(2300)

    capture(

        page,

        "homepage",

        "Why AgentOps?",

        height=1150

    )


# ============================================================
# 5. OPERATIONS OVERVIEW
# ============================================================

def capture_overview(page):

    click_text(page, "Overview")

    capture(

        page,

        "overview",

        "Predicted Risk Distribution",

        height=1400

    )


# ============================================================
# 6. BUSINESS ANALYTICS
# ============================================================

def capture_analytics(page):

    click_text(page, "Business Analytics")

    capture(

        page,

        "analytics",

        "Detailed Analysis",

        height=1350

    )


# ============================================================
# 7. MACHINE LEARNING PREDICTIONS
# ============================================================

def capture_predictions(page):

    click_text(page, "ML Predictions")

    capture(

        page,

        "predictions",

        "Download Predictions",

        height=1250

    )


# ============================================================
# 8. INDIVIDUAL ORDER PREDICTION
# ============================================================

def capture_order_prediction(page):

    click_text(page, "ML Predictions")

    click_text(page, "Individual Prediction")

    capture(

        page,

        "order_prediction",

        "Prediction Result",

        height=1400

    )


# ============================================================
# 9. MODEL PERFORMANCE
# ============================================================

def capture_model_performance(page):

    click_text(page, "ML Predictions")

    click_text(page, "Model Performance")

    capture(

        page,

        "model_performance",

        "Confusion Matrix",

        height=1500

    )


# ============================================================
# 10. AI ASSISTANT
# ============================================================

def capture_assistant(page):

    click_text(page, "AI Assistant")

    chat = page.get_by_placeholder(

        "Ask AgentOps a business question..."

    )

    chat.fill(

        "Which courier has the highest and "
        "lowest delay rate?"

    )

    chat.press("Enter")

    capture(

        page,

        "assistant",

        "Lowest historical delay rate",

        height=900

    )


# ============================================================
# 11. PDF REPORT GENERATION
# ============================================================

def capture_reports(page):

    click_text(page, "Reports")

    click_text(page, "Generate PDF Report")

    capture(

        page,

        "report",

        "Download PDF Report",

        height=960

    )


# ============================================================
# 12. EMAIL APPROVAL SIMULATION
# ============================================================

def capture_email(page):

    click_text(page, "Email Automation")

    click_text(page, "Approve Draft")

    capture(

        page,

        "email",

        "Draft approved in simulation mode. "
        "No email was sent.",

        height=1300

    )


# ============================================================
# 13. SWAGGER DOCUMENTATION
# ============================================================

def capture_swagger(page):

    print("\nCapturing Swagger documentation...")

    page.goto(

        SWAGGER_URL,

        wait_until="domcontentloaded",

        timeout=15000

    )

    page.set_viewport_size({

        "width": 1440,

        "height": 1500

    })

    page.locator(".opblock").first.wait_for(

        state="visible",

        timeout=15000

    )

    page.wait_for_timeout(1500)

    output_path = SCREENSHOT_DIR / "swagger.png"

    page.screenshot(

        path=str(output_path),

        full_page=False

    )

    captured.append("swagger")

    print("[SAVED] swagger.png")


# ============================================================
# 14. MAIN WORKFLOW
# ============================================================

def main():

    print("=" * 65)

    print("AGENTOPS - AUTOMATED SCREENSHOT GENERATION")

    print("=" * 65)

    tasks = [

        ("Homepage", capture_homepage),

        ("Overview", capture_overview),

        ("Analytics", capture_analytics),

        ("ML Predictions", capture_predictions),

        ("Individual Prediction", capture_order_prediction),

        ("Model Performance", capture_model_performance),

        ("AI Assistant", capture_assistant),

        ("Reports", capture_reports),

        ("Email Automation", capture_email),

        ("Swagger", capture_swagger)

    ]

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(

            headless=True

        )

        page = browser.new_page(

            viewport={

                "width": 1440,

                "height": 1250

            },

            device_scale_factor=1,

            color_scheme="dark"

        )

        page.set_default_timeout(20000)

        try:

            for task_name, task_function in tasks:

                try:

                    task_function(page)

                except PlaywrightTimeoutError:

                    print(
                        f"[TIMEOUT] {task_name}"
                    )

                    failed.append(task_name)

                except Exception as error:

                    print(
                        f"[FAILED] {task_name}: {error}"
                    )

                    failed.append(task_name)

        finally:

            browser.close()

    print("\n" + "=" * 65)

    print("SCREENSHOT GENERATION SUMMARY")

    print("=" * 65)

    print("Successful:", len(captured))

    print("Failed:", len(failed))

    print("Output:", SCREENSHOT_DIR)

    if failed:

        print("\nFailed sections:")

        for name in failed:

            print("-", name)

    else:

        print(
            "\nAll screenshots generated successfully!"
        )


# ============================================================
# 15. PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()