"""
utils/ai_helper.py
------------------
Gemini AI integration for the Failure Explainer (Task 3 - Option A).

What this does:
  When a Playwright test fails, this module is called automatically.
  It sends the failure details (error message + screenshot path) to
  Google Gemini and gets back a plain-English explanation of what broke,
  plus a suggested fix. That explanation is then embedded into the
  HTML test report.

Why Option A (Failure Explainer) over Option B (Flaky Test Classifier):
  Failure Explainer gives immediate, actionable value per test — it
  tells the engineer exactly what went wrong and how to fix it without
  them having to dig through logs. This is more practical for a
  fast-moving team and demonstrates real LLM integration in the test
  lifecycle, not just post-processing.
"""

import os
import base64
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load API key from .env file
load_dotenv()


def get_gemini_client():
    """
    Initialize and return the Gemini client.
    Raises a clear error if the API key is missing.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise EnvironmentError(
            "GEMINI_API_KEY is not set in your .env file. "
            "Please add your Gemini API key to d:\\SDET -1\\.env"
        )
    return genai.Client(api_key=api_key)


def explain_test_failure(
    test_name: str,
    error_message: str,
    page_url: str,
    screenshot_path: str = None,
) -> dict:
    """
    Send test failure details to Gemini and get back an explanation.

    Args:
        test_name:       Name of the test that failed (e.g. 'test_login_invalid_password')
        error_message:   The raw exception/error text from pytest
        page_url:        The URL the browser was on when the failure occurred
        screenshot_path: Optional path to a screenshot PNG taken at failure moment

    Returns:
        A dict with:
          - 'explanation': plain-English description of what went wrong
          - 'suggested_fix': concrete suggestion to resolve the issue
          - 'raw_response': full Gemini response text
    """
    client = get_gemini_client()

    prompt = f"""
You are an expert QA engineer reviewing a Playwright test failure.

## Failed Test
- **Test Name**: {test_name}
- **Page URL at failure**: {page_url}

## Error Message
```
{error_message}
```

## Your Task
1. In 2-3 sentences, explain in plain English what went wrong — as if explaining to a developer who didn't write the test.
2. Give one concrete, specific suggestion to fix this failure.

## Response Format (use exactly this structure)
**What went wrong:**
<your explanation here>

**Suggested fix:**
<your fix here>
"""

    contents = [prompt]

    # If a screenshot exists, attach it so Gemini can visually inspect the page
    if screenshot_path and os.path.exists(screenshot_path):
        with open(screenshot_path, "rb") as img_file:
            image_bytes = img_file.read()
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                types.Part.from_text(text=prompt),
                types.Part.from_bytes(data=base64.b64decode(image_b64), mime_type="image/png"),
            ],
        )
    else:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

    raw_text = response.text.strip()

    # Parse the structured response
    explanation = ""
    suggested_fix = ""

    if "**What went wrong:**" in raw_text:
        parts = raw_text.split("**Suggested fix:**")
        explanation = parts[0].replace("**What went wrong:**", "").strip()
        suggested_fix = parts[1].strip() if len(parts) > 1 else "See full response."
    else:
        # Fallback if Gemini didn't follow the format exactly
        explanation = raw_text
        suggested_fix = "Review the full AI response above."

    return {
        "explanation": explanation,
        "suggested_fix": suggested_fix,
        "raw_response": raw_text,
    }
