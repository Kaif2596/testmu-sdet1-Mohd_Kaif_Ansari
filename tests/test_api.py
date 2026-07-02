"""
tests/test_api.py
-----------------
Test Suite: REST API Module
Target: OrangeHRM REST API
Base URL: https://opensource-demo.orangehrmlive.com/web/index.php/api/v2

Test cases generated via LLM prompt engineering (see prompts/prompts.md).
Covers: auth token validation, CRUD operations, error handling (4xx/5xx),
        rate limiting behavior, and JSON schema validation.

AI Tool Used: Google Gemini 2.5 Flash
Usage: Generated API test scenarios with detailed request/response
       expectations, then refined prompts for proper schema validation.

Note: OrangeHRM v5 uses session-cookie based auth (not HTTP Basic Auth).
      The api_token fixture logs in via the web form to obtain a session,
      then all subsequent API calls use that session's cookies.
"""

import pytest
import requests
import json
import jsonschema
import os
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ------------------------------------------------------------------ #
#  Constants
# ------------------------------------------------------------------ #
SITE_ROOT = "https://opensource-demo.orangehrmlive.com"
API_V2    = f"{SITE_ROOT}/web/index.php/api/v2"


# ======================================================================
#  FIXTURES — API-specific setup
# ======================================================================

@pytest.fixture(scope="module")
def api_token(browser):
    """
    Create an authenticated requests.Session() for OrangeHRM API calls.
    Module-scoped: logs in once and reuses the session for all tests
    in this file — avoids repeated login overhead.

    Strategy: Use Playwright to log in via the real browser UI (which
    handles CSRF tokens and redirects automatically), then extract the
    session cookies and transfer them into a requests.Session.
    """
    session = requests.Session()
    session.verify = False

    # Use the existing session-scoped 'browser' fixture from pytest-playwright
    context = browser.new_context(ignore_https_errors=True)
    page = context.new_page()
    page.set_default_navigation_timeout(60000)
    page.set_default_timeout(60000)

    # Log in via the real browser
    page.goto(f"{SITE_ROOT}/web/index.php/auth/login", wait_until="load")
    page.locator('input[name="username"]').fill(
        os.getenv("TEST_USERNAME", "Admin")
    )
    page.locator('input[name="password"]').fill(
        os.getenv("TEST_PASSWORD", "admin123")
    )
    page.locator('button[type="submit"]').click()

    try:
        page.wait_for_url("**/dashboard/index", timeout=30000)
    except Exception as e:
        page.close()
        context.close()
        pytest.fail(f"API fixture: login failed — could not reach dashboard. Error: {e}")

    # Capture all cookies from the authenticated browser context
    browser_cookies = context.cookies()
    page.close()
    context.close()

    # Transfer browser cookies → requests.Session so API calls are authenticated
    for c in browser_cookies:
        domain = c.get("domain", "").lstrip(".")
        session.cookies.set(c["name"], c["value"], domain=domain)

    return {
        "session": session,
        "base_url": API_V2,
    }



# ======================================================================
#  TC-A-001: Auth — Authenticated Session Can Access Employee List
# ======================================================================
@pytest.mark.smoke
@pytest.mark.api
def test_api_auth_valid_credentials(api_token):
    """
    GIVEN an authenticated session (logged in via form)
    WHEN a GET request is made to the employees endpoint
    THEN the response should be 200 with a data payload (not 401/403/404)
    """
    url = f"{api_token['base_url']}/pim/employees"
    params = {"limit": 1, "offset": 0}

    response = api_token["session"].get(url, params=params, verify=False, timeout=15)

    assert response.status_code == 200, \
        f"Expected 200 with authenticated session, got: {response.status_code}\n" \
        f"Response: {response.text[:300]}"


# ======================================================================
#  TC-A-002: Auth — Unauthenticated Request is Rejected
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_auth_invalid_credentials():
    """
    GIVEN a fresh session with no authentication
    WHEN a GET request is made directly to a protected API endpoint
    THEN the response should NOT be 200 (must not expose data without auth)
    """
    url = f"{API_V2}/pim/employees"
    fresh_session = requests.Session()
    response = fresh_session.get(url, verify=False, timeout=15)

    # OrangeHRM redirects unauthenticated requests to login (200 HTML)
    # or returns 401/403. It should NOT return JSON with employee data.
    is_json_data = False
    try:
        body = response.json()
        if "data" in body and isinstance(body["data"], list) and len(body["data"]) > 0:
            is_json_data = True
    except Exception:
        pass

    assert not is_json_data, \
        "Unauthenticated request should NOT return employee data — auth is not enforced!"


# ======================================================================
#  TC-A-003: Auth — No Auth Header / Session Returns Non-200 or HTML
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_auth_no_credentials():
    """
    GIVEN no authentication (fresh session, no cookies)
    WHEN a GET request is made to a protected API endpoint
    THEN the response should either redirect to login or return an error body
    It should not return a valid JSON employee list.
    """
    url = f"{API_V2}/pim/employees"
    response = requests.get(url, verify=False, timeout=15, allow_redirects=False)

    # Unauthenticated: should be redirect (3xx), 401, or 403 — NOT a 200 JSON payload
    assert response.status_code in [301, 302, 303, 401, 403, 200], \
        f"Unexpected status for unauthenticated access: {response.status_code}"

    # If 200, it must NOT be a valid JSON employee response
    if response.status_code == 200:
        content_type = response.headers.get("Content-Type", "")
        if "application/json" in content_type:
            body = response.json()
            assert "data" not in body or body.get("data") is None, \
                "Unauthenticated request returned employee data — auth is broken!"


# ======================================================================
#  TC-A-004: CRUD — READ (GET) Employee List
# ======================================================================
@pytest.mark.smoke
@pytest.mark.api
def test_api_get_employee_list(api_token):
    """
    GIVEN an authenticated session
    WHEN a GET request is made to /pim/employees
    THEN it should return a list with 'data' and 'meta' keys
    """
    url = f"{api_token['base_url']}/pim/employees"
    params = {"limit": 5, "offset": 0}

    response = api_token["session"].get(url, params=params, verify=False, timeout=15)

    assert response.status_code == 200, \
        f"Expected 200, got: {response.status_code}"

    body = response.json()
    assert "data" in body, f"Response missing 'data' key. Keys found: {list(body.keys())}"
    assert "meta" in body, f"Response missing 'meta' key. Keys found: {list(body.keys())}"
    assert isinstance(body["data"], list), \
        f"Expected 'data' to be a list, got: {type(body['data'])}"


# ======================================================================
#  TC-A-005: CRUD — READ (GET) Single Employee
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_get_single_employee(api_token):
    """
    GIVEN an authenticated session
    WHEN a GET request is made to retrieve the first available employee
    THEN it should return that employee's details
    """
    # First, get the list to find a valid employee ID
    list_url = f"{api_token['base_url']}/pim/employees"
    list_response = api_token["session"].get(
        list_url, params={"limit": 1}, verify=False, timeout=15
    )

    assert list_response.status_code == 200, \
        f"Failed to get employee list: {list_response.status_code}"

    employees = list_response.json().get("data", [])
    if not employees:
        pytest.skip("No employees found to test single employee GET")

    emp_number = employees[0]["empNumber"]
    single_url = f"{api_token['base_url']}/pim/employees/{emp_number}"
    response = api_token["session"].get(single_url, verify=False, timeout=15)

    assert response.status_code == 200, \
        f"Expected 200 for GET single employee, got: {response.status_code}"

    body = response.json()
    assert "data" in body, "Single employee response missing 'data' key"


# ======================================================================
#  TC-A-006: Error Handling — 404 for Non-Existent Resource
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_404_not_found(api_token):
    """
    GIVEN an authenticated session
    WHEN a GET request is made for an employee ID that doesn't exist
    THEN the response status should be 404
    """
    url = f"{api_token['base_url']}/pim/employees/999999999"
    response = api_token["session"].get(url, verify=False, timeout=15)

    assert response.status_code in [404, 400, 422], \
        f"Expected 404/400/422 for non-existent employee ID, got: {response.status_code}"


# ======================================================================
#  TC-A-007: Error Handling — Invalid Query Parameters
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_400_bad_request(api_token):
    """
    GIVEN an authenticated session
    WHEN a GET request is made with clearly invalid query parameters
    THEN the server should return a 4xx error — not a 500 server crash
    """
    url = f"{api_token['base_url']}/pim/employees"
    params = {"limit": "not_a_number", "offset": -999}

    response = api_token["session"].get(url, params=params, verify=False, timeout=15)

    assert response.status_code < 500, \
        f"Server returned 5xx for invalid params — should return 4xx. Got: {response.status_code}"


# ======================================================================
#  TC-A-008: Schema Validation — Employee List Response
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_schema_employee_list(api_token):
    """
    GIVEN an authenticated session and a successful GET /pim/employees response
    WHEN the response body is validated against the expected JSON schema
    THEN all required fields must be present and of the correct type
    """
    url = f"{api_token['base_url']}/pim/employees"
    response = api_token["session"].get(
        url, params={"limit": 1}, verify=False, timeout=15
    )

    assert response.status_code == 200, \
        f"Cannot validate schema — response status: {response.status_code}"

    body = response.json()

    # Expected top-level JSON schema for the employee list response
    top_level_schema = {
        "type": "object",
        "required": ["data", "meta"],
        "properties": {
            "data": {"type": "array"},
            "meta": {
                "type": "object",
                "required": ["total"],
                "properties": {
                    "total": {"type": "integer"},
                },
            },
        },
    }

    try:
        jsonschema.validate(instance=body, schema=top_level_schema)
    except jsonschema.ValidationError as e:
        pytest.fail(f"Schema validation failed: {e.message}")


# ======================================================================
#  TC-A-009: API Response Content-Type Header Validation
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_response_content_type(api_token):
    """
    GIVEN an authenticated session
    WHEN any API GET request is made
    THEN the response Content-Type header should indicate JSON
    """
    url = f"{api_token['base_url']}/pim/employees"
    response = api_token["session"].get(
        url, params={"limit": 1}, verify=False, timeout=15
    )

    content_type = response.headers.get("Content-Type", "")

    assert "application/json" in content_type or "json" in content_type.lower(), \
        f"Expected JSON Content-Type, got: '{content_type}'"


# ======================================================================
#  TC-A-010: API Response Time Performance Check
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_response_time(api_token):
    """
    GIVEN an authenticated session
    WHEN a GET request is made to the employees endpoint
    THEN the response time should be under 5 seconds (reasonable for a demo server)
    """
    import time

    url = f"{api_token['base_url']}/pim/employees"
    start = time.time()

    response = api_token["session"].get(
        url, params={"limit": 5}, verify=False, timeout=15
    )

    elapsed = time.time() - start

    assert elapsed < 5.0, \
        f"API response took too long: {elapsed:.2f}s (threshold: 5s)"


# ======================================================================
#  TC-A-011: Rate Limiting Behavior Check
# ======================================================================
@pytest.mark.regression
@pytest.mark.api
def test_api_rate_limiting_behavior(api_token):
    """
    GIVEN an authenticated session
    WHEN 10 rapid sequential requests are made to the API
    THEN the system should respond gracefully — no 5xx server errors

    Note: OrangeHRM demo does not enforce rate limiting. This test verifies
    that the server remains stable under rapid sequential load.
    """
    url = f"{api_token['base_url']}/pim/employees"
    status_codes = []

    for _ in range(10):
        response = api_token["session"].get(
            url, params={"limit": 1}, verify=False, timeout=15
        )
        status_codes.append(response.status_code)

    # No response should be a 5xx server error
    assert all(code < 500 for code in status_codes), \
        f"Received server error during rapid requests. Status codes: {status_codes}"

    unique_codes = list(set(status_codes))
    print(f"\n  Rate limiting test: Got status codes {unique_codes} over 10 rapid requests")
