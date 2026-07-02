"""
conftest.py
-----------
pytest's special configuration file. This is the HEART of the framework.

What this file does:
  1. Sets up the browser before every test (via pytest-playwright's built-in fixtures)
  2. Loads environment variables from .env
  3. Provides helper fixtures: credentials, base_url, authenticated_page
  4. Hooks into pytest's failure detection — when a test fails,
     it automatically calls Gemini AI to explain why, then attaches
     that explanation to the HTML report (Task 3 - Failure Explainer)

How pytest finds this:
  pytest automatically looks for conftest.py in the project root.
  You never import it — pytest loads it on its own.

Key concepts:
  - @pytest.fixture: A setup/teardown function that tests can 'request'
  - yield: Everything before yield = setup, everything after = teardown
  - pytest_runtest_makereport: A special hook called after each test phase
  - pytest-playwright provides: 'page', 'browser', 'context' fixtures automatically
"""

import pytest
import os
from dotenv import load_dotenv

# Load .env variables so all tests can access them via os.getenv()
load_dotenv()


# ======================================================================
#  PLAYWRIGHT BROWSER CONFIGURATION
#  pytest-playwright reads these to configure the browser launch.
# ======================================================================

@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """
    Extend the default browser context with our custom settings.
    pytest-playwright automatically picks up this fixture.
    """
    return {
        **browser_context_args,
        "viewport": {"width": 1280, "height": 720},
        "ignore_https_errors": True,
    }


@pytest.fixture(autouse=True)
def configure_page_timeouts(page):
    """
    Automatically applied to every test.
    Sets generous timeouts because the OrangeHRM demo server is shared and slow.
      - set_default_timeout:            60s for all locator/element operations
      - set_default_navigation_timeout: 60s for page.goto() / wait_for_url()
    """
    page.set_default_timeout(60000)
    page.set_default_navigation_timeout(60000)


# ======================================================================
#  APPLICATION FIXTURES
#  These provide test data and app-level configuration.
# ======================================================================

@pytest.fixture(scope="function")
def app_url():
    """Return the base URL from .env for use in tests."""
    return os.getenv("BASE_URL", "https://opensource-demo.orangehrmlive.com")


@pytest.fixture(scope="function")
def app_api_url():
    """Return the API base URL from .env for use in API tests."""
    return os.getenv(
        "API_BASE_URL",
        "https://opensource-demo.orangehrmlive.com/web/index.php/api/v2"
    )


@pytest.fixture(scope="function")
def test_credentials():
    """Return login credentials as a dict."""
    return {
        "username": os.getenv("TEST_USERNAME", "Admin"),
        "password": os.getenv("TEST_PASSWORD", "admin123"),
    }


@pytest.fixture(scope="function")
def browser_page(page):
    """
    Alias for pytest-playwright's built-in 'page' fixture.
    Gives us a named fixture consistent with our test code.
    'page' is already a fresh Chromium tab per test — pytest-playwright handles this.
    """
    return page


@pytest.fixture(scope="function")
def authenticated_page(page, test_credentials):
    """
    A fixture that provides a browser page already logged in.
    Tests that need an authenticated session request this fixture
    instead of 'browser_page' and skip the login step entirely.

    Uses pytest-playwright's built-in 'page' fixture internally.
    """
    from pages.login_page import LoginPage

    login = LoginPage(page)
    login.open()
    login.login(test_credentials["username"], test_credentials["password"])
    # Wait for dashboard to confirm login succeeded
    page.wait_for_url("**/dashboard/index", timeout=15000)

    yield page


# ======================================================================
#  TASK 3: AI FAILURE EXPLAINER HOOK
#  This is the core of the LLM integration.
#
#  pytest_runtest_makereport is a pytest hook that runs after each
#  test phase (setup, call, teardown). We use it to detect failures
#  and trigger the AI explainer.
# ======================================================================

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    After every test call phase:
      - If PASSED → do nothing
      - If FAILED → capture details, call Gemini, attach explanation to report
    """
    outcome = yield  # Run the actual test and collect the result
    report = outcome.get_result()

    # We only care about the 'call' phase (the actual test body),
    # not 'setup' or 'teardown' phases
    if report.when != "call":
        return

    # Attach extras list to the report so we can add to it
    if not hasattr(report, "extras"):
        report.extras = []

    # Only trigger AI explainer on failures
    if report.failed:
        _handle_failure(item, report)


def _handle_failure(item, report):
    """
    Core failure handler. Gathers context and calls the AI explainer.
    Called automatically when a test fails.
    """
    from utils.ai_helper import explain_test_failure
    from utils.reporter import attach_ai_explanation, attach_error_message

    test_name = item.name

    # Extract the error message from the traceback
    error_message = str(report.longrepr) if report.longrepr else "No error details available."
    # Truncate very long error messages to avoid token limits
    if len(error_message) > 2000:
        error_message = error_message[:2000] + "\n... [truncated]"

    # Try to get current page URL and take a screenshot
    page_url = "Unknown"
    screenshot_path = None

    # pytest-playwright stores the page in the 'page' fixture or our aliases
    for fixture_name in ["authenticated_page", "browser_page", "page"]:
        if fixture_name in item.funcargs:
            page = item.funcargs[fixture_name]
            try:
                page_url = page.url
                screenshot_path = f"reports/screenshots/{test_name}_failure.png"
                os.makedirs("reports/screenshots", exist_ok=True)
                page.screenshot(path=screenshot_path, full_page=True)
            except Exception:
                pass  # Page may already be closed
            break

    # Call Gemini AI to explain the failure
    try:
        ai_result = explain_test_failure(
            test_name=test_name,
            error_message=error_message,
            page_url=page_url,
            screenshot_path=screenshot_path,
        )
        attach_ai_explanation(report.extras, ai_result)

        # Also print to terminal for immediate visibility
        print(f"\n🤖 AI Explanation for '{test_name}':")
        print(f"   What went wrong: {ai_result['explanation']}")
        print(f"   Suggested fix:   {ai_result['suggested_fix']}\n")

    except EnvironmentError as e:
        # API key not configured — warn but don't crash
        attach_error_message(report.extras, str(e))
    except Exception as e:
        attach_error_message(report.extras, f"AI call failed: {str(e)}")
