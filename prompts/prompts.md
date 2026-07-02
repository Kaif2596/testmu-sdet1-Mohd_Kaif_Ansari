# Prompts Used for Test Case Generation
> Task 2 — SDET-1 Assessment | TestMu AI
> All prompts are listed exactly as written. No cleanup after the fact.

---

## Module 1: Login

### Prompt (Version 1 — Initial)

```
Write Playwright Python tests for login page
```

**What didn't work:**
The output was too generic — it gave a single test with no structure, hardcoded selectors
that didn't match OrangeHRM, and no edge cases like brute-force or SQL injection.
The test wasn't inside a class or using any pattern. This prompt was too vague.

---

### Prompt (Version 2 — Refined)

```
You are a senior QA engineer using Playwright with Python and pytest.

Target application: OrangeHRM Demo at https://opensource-demo.orangehrmlive.com/web/index.php/auth/login

Generate comprehensive test cases for the Login module using the Page Object Model pattern. 
Each test must be a separate pytest function with:
- A descriptive function name (test_login_<scenario>)
- A docstring describing the Given/When/Then scenario
- Proper assertions with meaningful failure messages
- Use of a LoginPage class that encapsulates all selectors

Cover these specific scenarios:
1. Valid login with correct credentials (Admin/admin123) → redirects to dashboard
2. Invalid password with valid username → shows 'Invalid credentials' error
3. Invalid username with valid password → shows error message
4. Both fields empty, click Login → shows 'Required' validation on both fields
5. Empty username only → shows required error on username field
6. Empty password only → shows required error on password field
7. Forgot password link click → navigates to /requestPasswordResetCode
8. Submit forgot password form → shows confirmation message
9. SQL injection in username field → shows error, does not log in
10. 5 consecutive wrong password attempts → any protective response (lockout/CAPTCHA)
11. Page title contains 'OrangeHRM'
12. Logout after login → redirects to login and blocks dashboard re-access

OrangeHRM CSS selectors to use:
- Username: input[name="username"]
- Password: input[name="password"]
- Login button: button[type="submit"]
- Error alert: .oxd-alert-content-text
- Forgot password: .orangehrm-login-forgot > p
- Required errors: .oxd-input-field-error-message

Return only the test functions and a LoginPage class. Use pytest fixtures for browser setup.
```

**What changed from v1:**
Added specific target URL, CSS selectors from the actual page, a list of exactly 12 scenarios,
asked for POM pattern explicitly, specified assertion message format. This version produced
structured, runnable code on the first try.

**What still needed manual fixing:**
The fixture setup assumed Playwright was already configured — I had to adapt the fixtures
to work with the conftest.py setup.

---

## Module 2: Dashboard

### Prompt (Version 1 — Initial)

```
Generate Playwright tests for a dashboard page
```

**What didn't work:**
Completely generic. Generated tests for a fictional dashboard with non-existent selectors.
No specific URL, no real assertions, no POM pattern.

---

### Prompt (Version 2 — Refined)

```
You are a senior QA engineer using Playwright with Python and pytest.

Target: OrangeHRM Dashboard at https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index
Note: This page requires a logged-in session. Use an `authenticated_page` pytest fixture.

Generate test cases for the Dashboard module using the Page Object Model pattern.
The DashboardPage class should include selectors for: topbar, sidebar, widgets, user dropdown.

Cover these scenarios:
1. Dashboard loads after login → topbar, sidebar, and widgets all visible
2. Breadcrumb title shows 'Dashboard'
3. At least 3 widgets are present in the widget grid
4. Quick Launch widget is visible
5. Sidebar contains: Admin, PIM, Leave, Time menu items
6. Top-right header shows the logged-in username
7. Current URL contains '/dashboard/index'
8. Clicking 'Admin' in sidebar navigates to Admin module
9. Responsive layout: no horizontal overflow at 1280x720 viewport
10. Direct URL access without login → redirects to /auth/login (permission-based visibility)
11. Sidebar search (if present) filters items when typing 'Leave'

OrangeHRM selectors to use:
- Breadcrumb title: .oxd-topbar-header-breadcrumb h6
- Widget containers: .oxd-grid-item
- Quick launch: .orangehrm-quick-launch
- Sidebar: .oxd-sidepanel-body
- Menu items: .oxd-main-menu-item
- User dropdown: .oxd-userdropdown
- Username text: .oxd-userdropdown-name

Return test functions using the DashboardPage POM class. Use `authenticated_page` fixture
(already logged in) for tests that need a session, `browser_page` for unauthenticated tests.
```

**What changed from v1:**
Specified the exact OrangeHRM URL and selectors from the live page, called out which
tests need auth vs unauthenticated, listed 11 specific scenarios, and explicitly asked
for separation of authenticated vs unauthenticated fixtures. Output was clean and usable.

**What still needed manual fixing:**
Sidebar search test needed a `pytest.skip()` guard since OrangeHRM's demo may
or may not render that input depending on version.

---

## Module 3: REST API

### Prompt (Version 1 — Initial)

```
Write API tests for REST endpoints using Python requests library
```

**What didn't work:**
Output contained no base URL, no auth handling, placeholder endpoint names
like `/api/resource`, and no schema validation at all.

---

### Prompt (Version 2 — Refined)

```
You are a senior QA engineer writing REST API tests using Python pytest and the `requests` library.

Target API: OrangeHRM REST API
Base URL: https://opensource-demo.orangehrmlive.com/web/index.php/api/v2
Auth method: HTTP Basic Auth with credentials Admin:admin123 (encode to Base64)

Generate test cases covering:
1. Valid credentials → GET /employees returns 200 with data and meta keys
2. Invalid credentials → GET /employees returns 401 Unauthorized
3. No auth header → GET /employees returns 401 or 403
4. CRUD READ → GET /employees with limit=5 returns list of employees
5. CRUD READ single → GET /employees/7 returns employee data or 404
6. Error handling → GET /employees/999999999 (non-existent) returns 404 or 400
7. Error handling → GET /employees with limit="not_a_number" returns 400, NOT 500
8. Schema validation → GET /employees response body validates against schema:
   { data: array, meta: { total: integer } }
   Use jsonschema library for validation.
9. Content-Type header → response must include 'application/json'
10. Response time → GET /employees completes in under 5 seconds
11. Rate limiting → 10 rapid sequential requests should not produce any 5xx response

Additional requirements:
- Use a module-scoped pytest fixture to get an authenticated requests.Session()
- Include import for: requests, base64, json, jsonschema, time
- Each test should have a descriptive docstring in Given/When/Then format
- Assertion failure messages must explain what was expected vs what was received

Return only runnable pytest code with all necessary fixtures.
```

**What changed from v1:**
Provided the actual base URL and auth method, specified 11 exact scenarios with HTTP
methods and endpoints, added explicit schema structure, asked for jsonschema import,
and required session-scoped fixtures. This produced structured, runnable code.

**What still needed manual fixing:**
The OrangeHRM demo uses session-cookie auth (not pure Basic Auth), so the auth fixture
needed a CSRF token extraction step added manually.
