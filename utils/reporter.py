"""
utils/reporter.py
-----------------
Utilities to attach AI-generated failure explanations to the pytest-html report.

How it works:
  pytest-html allows you to add "extras" to each test report entry.
  When a test fails, conftest.py calls this module to format the
  Gemini response into nice HTML and attach it as an extra section
  in the report — right next to the failure traceback.
"""

from pytest_html import extras as html_extras


def attach_ai_explanation(report_extras: list, ai_result: dict) -> None:
    """
    Append a formatted AI explanation block to a test's report extras.

    Args:
        report_extras: The 'extras' list from pytest_html (modified in place)
        ai_result:     The dict returned by ai_helper.explain_test_failure()
    """
    explanation = ai_result.get("explanation", "No explanation available.")
    suggested_fix = ai_result.get("suggested_fix", "No fix suggested.")

    html_block = f"""
    <div style="
        background: #1a1a2e;
        border-left: 4px solid #e94560;
        border-radius: 6px;
        padding: 16px 20px;
        margin-top: 12px;
        font-family: 'Segoe UI', sans-serif;
        color: #eaeaea;
    ">
        <h3 style="margin:0 0 10px 0; color:#e94560; font-size:14px; text-transform:uppercase; letter-spacing:1px;">
            🤖 AI Failure Explainer (Gemini 2.5 Flash)
        </h3>
        <p style="margin:0 0 8px 0; font-size:13px; line-height:1.6;">
            <strong style="color:#a8dadc;">What went wrong:</strong><br/>
            {explanation}
        </p>
        <p style="margin:0; font-size:13px; line-height:1.6;">
            <strong style="color:#a8dadc;">Suggested fix:</strong><br/>
            {suggested_fix}
        </p>
    </div>
    """

    report_extras.append(html_extras.html(html_block))


def attach_error_message(report_extras: list, message: str) -> None:
    """
    Attach a plain error message when the AI call itself fails
    (e.g., missing API key, network error).
    """
    html_block = f"""
    <div style="
        background: #2a1a1a;
        border-left: 4px solid #ff9800;
        border-radius: 6px;
        padding: 12px 16px;
        margin-top: 12px;
        font-family: monospace;
        color: #ff9800;
        font-size: 12px;
    ">
        ⚠️ AI Explainer unavailable: {message}
    </div>
    """
    report_extras.append(html_extras.html(html_block))
