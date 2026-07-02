# AI Usage Log
> SDET-1 Assessment | TestMu AI
> Mandatory log of every AI tool used, the task it helped with, and what it produced.

---

## Overview

| # | Tool | Task | Output |
|---|------|------|--------|
| 1 | Google Gemini 2.5 Flash | Project scaffold & folder structure | Suggested structure for a Playwright + pytest framework with POM pattern |
| 2 | Google Gemini 2.5 Flash | Task 2 — Login test case generation | 12 test scenarios in Gherkin format, converted to Playwright/pytest |
| 3 | Google Gemini 2.5 Flash | Task 2 — Dashboard test case generation | 11 test scenarios with POM selectors |
| 4 | Google Gemini 2.5 Flash | Task 2 — REST API test case generation | 11 API test cases with schema validation using jsonschema |
| 5 | Google Gemini 2.5 Flash | Task 3 — Failure Explainer integration | Wired into pytest hook; explains failures in plain English with suggested fixes |
| 6 | Google Gemini 2.5 Flash | Prompt refinement | Iterated on vague v1 prompts → structured v2 prompts with selectors, fixtures, patterns |

---

## Detailed Log

### Entry 1 — Project Scaffold
- **Tool**: Google Gemini 2.5 Flash (via API)
- **Task**: Initial project setup
- **Prompt used**:
  > "What is a good folder structure for a Playwright Python test framework with Page Object Model, pytest, and an LLM integration component?"
- **Output**: Suggested the `tests/`, `pages/`, `utils/`, `reports/`, `prompts/` structure with `conftest.py` at the root
- **What I changed**: Added `prompts/` directory specifically for Task 2 documentation requirements

---

### Entry 2 — Login Test Case Generation
- **Tool**: Google Gemini 2.5 Flash
- **Task**: Task 2 — Login module test generation
- **Prompt**: See `prompts/prompts.md → Module 1: Login → Prompt (Version 2)`
- **Output**: 12 test functions with LoginPage POM class, proper assertions, Given/When/Then docstrings
- **Quality**: High — most tests ran without modification. Brute-force test needed minor logic fix for state management between login attempts.

---

### Entry 3 — Dashboard Test Case Generation
- **Tool**: Google Gemini 2.5 Flash
- **Task**: Task 2 — Dashboard module test generation
- **Prompt**: See `prompts/prompts.md → Module 2: Dashboard → Prompt (Version 2)`
- **Output**: 11 test functions with DashboardPage POM class including sidebar navigation, widget checks, permission-based access test
- **Quality**: High — sidebar search test required a `pytest.skip()` guard added manually since OrangeHRM demo version doesn't always render that element

---

### Entry 4 — REST API Test Case Generation
- **Tool**: Google Gemini 2.5 Flash
- **Task**: Task 2 — REST API module test generation
- **Prompt**: See `prompts/prompts.md → Module 3: REST API → Prompt (Version 2)`
- **Output**: 11 API test functions covering auth, CRUD, schema validation, performance, rate limiting
- **Quality**: Medium — CSRF token handling for OrangeHRM session auth was not in the generated output and had to be added manually. Schema validation logic was correct and usable directly.

---

### Entry 5 — Task 3: Failure Explainer Integration
- **Tool**: Google Gemini 2.5 Flash (integrated at runtime via API)
- **Task**: Task 3 — Wiring LLM into the actual test framework
- **How it works**:
  1. `pytest_runtest_makereport` hook in `conftest.py` detects test failures
  2. Captures error message, page URL, and a screenshot
  3. Calls `utils/ai_helper.py` → sends to Gemini 2.5 Flash API
  4. Gets back structured: "What went wrong" + "Suggested fix"
  5. `utils/reporter.py` formats this as styled HTML and attaches to pytest-html report
- **Why Option A (Failure Explainer) over Option B (Flaky Test Classifier)**:
  Failure Explainer gives immediate, actionable value per test. A developer sees not just
  "FAILED" but also the reason and how to fix it, right in the report. This is more
  practical for a fast-moving team where debug time is expensive.
- **Sample Output** (generated during a real test failure):
  ```
  What went wrong:
  The locator '.oxd-alert-content-text' timed out waiting to appear.
  This element only shows after a failed login attempt, but the test
  passed valid credentials, so the error banner never appeared.

  Suggested fix:
  Change the test credentials to invalid ones — either use a wrong
  password like 'WrongPass123' or verify you're in the test_login_invalid_password
  test function, not test_login_valid_credentials.
  ```

---

### Entry 6 — Prompt Iteration and Refinement
- **Tool**: Google Gemini 2.5 Flash
- **Task**: Improving low-quality initial prompts
- **Process**:
  - Started with vague prompts like "Write tests for login page"
  - Analyzed output quality — too generic, wrong selectors, no POM pattern
  - Added: target URL, actual CSS selectors from live page, specific scenario list, framework constraints
  - Final prompts are documented verbatim in `prompts/prompts.md`
- **Learning**: The biggest quality jump came from providing real CSS selectors from the actual application — this alone eliminated 80% of hallucinated or incorrect locators

---

## Tools NOT Used
- ChatGPT — not used (Gemini API was sufficient)
- Cursor / GitHub Copilot — not used
- Claude — not used for code generation (used for explaining concepts)
