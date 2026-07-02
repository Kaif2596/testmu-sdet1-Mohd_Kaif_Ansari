"""
tests/test_dashboard.py
------------------------
Test Suite: Dashboard Module
Target: OrangeHRM Demo — https://opensource-demo.orangehrmlive.com

Test cases generated via LLM prompt engineering (see prompts/prompts.md).
Covers: widget loading, sidebar navigation, user info display,
        permission-based visibility, and responsive layout validation.

AI Tool Used: Google Gemini 2.5 Flash
Usage: Generated Gherkin-style test scenarios, refined prompts to get
       framework-specific implementations with proper assertions.
"""

import pytest
from pages.dashboard_page import DashboardPage
from pages.login_page import LoginPage


# ======================================================================
#  TC-D-001: Dashboard Loads After Login
# ======================================================================
@pytest.mark.smoke
@pytest.mark.ui
def test_dashboard_loads_after_login(authenticated_page):
    """
    GIVEN a user has successfully logged in
    WHEN the dashboard page loads
    THEN all primary UI sections should be visible (topbar, sidebar, widgets)
    """
    dashboard = DashboardPage(authenticated_page)

    assert dashboard.is_dashboard_loaded(), \
        "Dashboard did not fully load — topbar or widgets missing"
    assert dashboard.is_sidebar_visible(), \
        "Sidebar navigation is not visible on the dashboard"


# ======================================================================
#  TC-D-002: Dashboard Title is Correct
# ======================================================================
@pytest.mark.smoke
@pytest.mark.ui
def test_dashboard_page_title(authenticated_page):
    """
    GIVEN the user is on the dashboard
    WHEN they check the page breadcrumb
    THEN it should display 'Dashboard'
    """
    dashboard = DashboardPage(authenticated_page)
    title = dashboard.get_dashboard_title()

    assert title == "Dashboard", \
        f"Expected breadcrumb title 'Dashboard', got: '{title}'"


# ======================================================================
#  TC-D-003: Dashboard Widgets Are Present
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_widgets_loaded(authenticated_page):
    """
    GIVEN the user is on the dashboard
    WHEN the page has loaded
    THEN at least 3 widget sections should be visible
    """
    dashboard = DashboardPage(authenticated_page)
    widget_count = dashboard.get_widget_count()

    assert widget_count >= 3, \
        f"Expected at least 3 dashboard widgets, found: {widget_count}"


# ======================================================================
#  TC-D-004: Quick Launch Widget is Visible
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_quick_launch_widget(authenticated_page):
    """
    GIVEN the user is on the dashboard
    WHEN the page loads
    THEN the Quick Launch widget should be visible
    """
    dashboard = DashboardPage(authenticated_page)

    assert dashboard.is_quick_launch_visible(), \
        "Quick Launch widget is not visible on the dashboard"


# ======================================================================
#  TC-D-005: Sidebar Navigation Contains Key Menu Items
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_sidebar_menu_items(authenticated_page):
    """
    GIVEN the user is on the dashboard
    WHEN they inspect the sidebar navigation
    THEN it should contain essential module links like Admin, PIM, Leave
    """
    dashboard = DashboardPage(authenticated_page)
    sidebar_items = dashboard.get_sidebar_items()

    # Convert to lowercase for case-insensitive check
    items_lower = [item.lower() for item in sidebar_items]

    expected_items = ["admin", "pim", "leave", "time"]
    for expected in expected_items:
        assert any(expected in item for item in items_lower), \
            f"Expected sidebar item '{expected}' not found. Found: {sidebar_items}"


# ======================================================================
#  TC-D-006: Logged-In User Name Displayed in Header
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_user_name_displayed(authenticated_page, test_credentials):
    """
    GIVEN the user is logged in as 'Admin'
    WHEN they look at the top-right of the header
    THEN their username or display name should be visible
    """
    dashboard = DashboardPage(authenticated_page)
    displayed_name = dashboard.get_logged_in_username()

    assert displayed_name is not None and len(displayed_name) > 0, \
        "No username is displayed in the top-right header area"


# ======================================================================
#  TC-D-007: Dashboard URL is Correct
# ======================================================================
@pytest.mark.smoke
@pytest.mark.ui
def test_dashboard_url(authenticated_page):
    """
    GIVEN the user is logged in
    WHEN they are redirected to the dashboard
    THEN the URL should contain '/dashboard/index'
    """
    assert "dashboard/index" in authenticated_page.url, \
        f"Expected dashboard URL, got: {authenticated_page.url}"


# ======================================================================
#  TC-D-008: Sidebar Navigation — Admin Module Link Works
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_navigate_to_admin(authenticated_page):
    """
    GIVEN the user is on the dashboard
    WHEN they click on the 'Admin' link in the sidebar
    THEN the page should navigate to the Admin module
    """
    dashboard = DashboardPage(authenticated_page)

    # Click the Admin link in the sidebar
    authenticated_page.locator('.oxd-main-menu-item:has-text("Admin")').first.click()
    authenticated_page.wait_for_url("**/admin/**", timeout=10000)

    assert "admin" in authenticated_page.url.lower(), \
        f"Expected to navigate to Admin module, got: {authenticated_page.url}"


# ======================================================================
#  TC-D-009: Dashboard Responsive Layout — Viewport Check
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_responsive_layout(authenticated_page):
    """
    GIVEN the user is on the dashboard on a standard 1280x720 viewport
    WHEN they check the page layout
    THEN the topbar and sidebar should remain visible without horizontal scroll
    """
    dashboard = DashboardPage(authenticated_page)

    # Check page doesn't have excessive horizontal scroll (width overflow)
    scroll_width = authenticated_page.evaluate("document.body.scrollWidth")
    viewport_width = authenticated_page.evaluate("window.innerWidth")

    assert scroll_width <= viewport_width + 20, \
        f"Page has horizontal overflow. scrollWidth={scroll_width}, viewportWidth={viewport_width}"
    assert dashboard.is_sidebar_visible(), \
        "Sidebar should be visible at 1280px viewport width"


# ======================================================================
#  TC-D-010: Dashboard — Direct URL Access Without Login (Permission Check)
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_direct_access_without_login(browser_page):
    """
    GIVEN a user is NOT logged in
    WHEN they try to directly navigate to the dashboard URL
    THEN they should be redirected to the login page (not granted access)
    """
    dashboard = DashboardPage(browser_page)
    dashboard.open()

    # Wait for any redirect to complete
    browser_page.wait_for_load_state("networkidle", timeout=10000)

    assert "auth/login" in browser_page.url, \
        f"Unauthenticated user should be redirected to login, got: {browser_page.url}"


# ======================================================================
#  TC-D-011: Search Functionality in Sidebar
# ======================================================================
@pytest.mark.regression
@pytest.mark.ui
def test_dashboard_sidebar_search(authenticated_page):
    """
    GIVEN the user is on the dashboard
    WHEN they type in the sidebar search box
    THEN matching menu items should be filtered/shown
    """
    search_box = authenticated_page.locator('.oxd-main-menu-search input')

    if search_box.is_visible():
        search_box.fill("Leave")
        authenticated_page.wait_for_timeout(500)

        # After typing 'Leave', only Leave-related items should be visible
        visible_items = authenticated_page.locator(
            '.oxd-main-menu-item:visible'
        ).all()
        item_texts = [item.inner_text().strip() for item in visible_items]

        assert any("Leave" in text for text in item_texts), \
            f"Expected 'Leave' menu item after search, got: {item_texts}"
    else:
        pytest.skip("Sidebar search box not present in this version")
