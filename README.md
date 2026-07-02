# testmu-sdet1-Mohd_Kaif_Ansari

AI-Native Test Framework — SDET-1 Assessment | TestMu AI

---

## What This Is

A production-grade Playwright + pytest test framework built as the SDET-1 take-home assessment for TestMu AI. It goes beyond standard UI automation by integrating Google Gemini AI directly into the test lifecycle — when a test fails, the framework automatically calls the LLM, explains what broke in plain English, and attaches the explanation to the HTML report.

---

## Tech Stack

| Component | Technology |
|---|---|
| Browser Automation | Playwright (Python) |
| Test Runner | pytest |
| Test Reports | pytest-html |
| AI Integration | Google Gemini 2.5 Flash API |
| API Testing | Python `requests` + `jsonschema` |
| Environment Config | `python-dotenv` |
| Target Application | OrangeHRM Demo |

---

## Project Structure

```
.
├── tests/
│   ├── test_login.py        # 12 Login test cases
│   ├── test_dashboard.py    # 11 Dashboard test cases
│   └── test_api.py          # 11 REST API test cases
│
├── pages/
│   ├── base_page.py         # Base POM with shared methods
│   ├── login_page.py        # Login page selectors & actions
│   └── dashboard_page.py    # Dashboard page selectors & actions
│
├── utils/
│   ├── ai_helper.py         # Gemini API integration (Task 3)
│   └── reporter.py          # Attaches AI explanations to reports
│
├── prompts/
│   └── prompts.md           # All LLM prompts (Task 2, verbatim)
│
├── reports/                 # Generated test reports & screenshots
├── conftest.py              # pytest config + AI Failure Explainer hook
├── pytest.ini               # pytest settings
├── requirements.txt         # Python dependencies
├── ai-usage-log.md          # Every AI tool used (mandatory)
└── .env                     # API keys (not committed to git)
```

---

## Setup

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/testmu-sdet1-Mohd_Kaif_Ansari.git
cd testmu-sdet1-Mohd_Kaif_Ansari
```

### 2. Create and Activate a Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers
```bash
playwright install chromium
```

### 5. Configure Environment Variables
Copy the example env file and add your Gemini API key:
```bash
# Edit .env and replace the placeholder with your actual key
GEMINI_API_KEY=your_actual_key_here
```

> **Note**: The `.env` file is in `.gitignore` and will never be committed to GitHub.

---

## Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Module
```bash
pytest tests/test_login.py       # Login tests only
pytest tests/test_dashboard.py   # Dashboard tests only
pytest tests/test_api.py         # API tests only
```

### Run by Marker
```bash
pytest -m smoke       # Quick sanity tests only
pytest -m regression  # Full regression suite
pytest -m api         # API tests only
pytest -m ui          # UI/browser tests only
```

### Run Without HTML Report (faster)
```bash
pytest --no-header -rN
```

### View the Report
After running, open `reports/report.html` in your browser. Failed tests will show an AI-generated explanation panel inside the report.

---

## Task 3: AI Failure Explainer (How It Works)

This is the core LLM integration. Here's the flow:

```
Test fails
    → conftest.py hook detects failure
        → captures: error message + page URL + screenshot
            → sends to Gemini 2.5 Flash API
                → gets back: "What went wrong" + "Suggested fix"
                    → styled HTML panel embedded in pytest-html report
```

**Why Option A (Failure Explainer) over Option B (Flaky Test Classifier):**

Failure Explainer gives immediate, per-test actionable value. When a test fails, the engineer sees not just `FAILED` with a cryptic traceback — they see plain-English reasoning and a concrete fix suggestion. This is more practical for a fast-moving QA team where debug time is expensive. Option B (Flaky Classifier) operates post-run and requires multiple run histories to be meaningful.

### Sample AI Output in Report

```
🤖 AI Failure Explainer (Gemini 2.5 Flash)

What went wrong:
The selector '.oxd-alert-content-text' timed out waiting to appear on the page.
This element only renders after a failed login attempt, but the credentials
used in this test were valid, so the error banner never appeared.

Suggested fix:
Verify that this test (test_login_invalid_password) is using invalid credentials.
The password should be something like 'WrongPassword123', not the valid 'admin123'.
Check the test_credentials fixture or the login() call parameters.
```

---

## Test Coverage Summary

| Module | Tests | Scenarios Covered |
|---|---|---|
| Login | 12 | Valid login, invalid creds, empty fields, forgot password, SQL injection, brute-force, logout |
| Dashboard | 11 | Widget loading, sidebar nav, user display, permission access, responsive layout |
| REST API | 11 | Auth validation, CRUD, 4xx/5xx errors, schema validation, rate limiting, performance |
| **Total** | **34** | |

---

## What I'd Build Next (With More Time)

1. **Self-Healing Locators** — Use Gemini to suggest alternative locators when an element isn't found, reducing test maintenance overhead
2. **Flaky Test Classifier** — Implement Option B alongside Option A; run tests 3x and feed log deltas to the LLM to classify instability
3. **Visual Regression Testing** — Capture baseline screenshots and use Gemini Vision to detect UI regressions across releases
4. **CI/CD Pipeline** — GitHub Actions workflow that runs tests on every PR and posts AI failure explanations as PR comments
5. **Test Generation from Figma** — Feed Figma specs directly to the LLM to auto-generate test cases before code is written

---

## AI Tools Used

See [`ai-usage-log.md`](./ai-usage-log.md) for the complete log of every AI tool, task, and output.

---

## Author

**Mohd Kaif Ansari**
Assessment Submission — SDET-1 | TestMu AI
