"""
pages/dashboard_page.py
------------------------
DashboardPage: Page Object Model for the OrangeHRM Dashboard page.

URL: https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index

The dashboard is the main landing page after a successful login.
It contains widgets (Time at Work, My Actions, Quick Launch, etc.)
and a sidebar navigation menu.
"""

from pages.base_page import BasePage
from playwright.sync_api import Page


class DashboardPage(BasePage):
    """
    Page Object for the OrangeHRM Dashboard page.
    """

    # ------------------------------------------------------------------ #
    #  Selectors
    # ------------------------------------------------------------------ #
    DASHBOARD_TITLE       = '.oxd-topbar-header-breadcrumb h6'
    WIDGET_CONTAINER      = '.oxd-grid-item'
    QUICK_LAUNCH_WIDGET   = '.orangehrm-quick-launch'
    SIDEBAR_MENU          = '.oxd-sidepanel-body'
    SIDEBAR_MENU_ITEMS    = '.oxd-main-menu-item'
    USER_DROPDOWN         = '.oxd-userdropdown'
    USER_DROPDOWN_NAME    = '.oxd-userdropdown-name'
    LOGOUT_OPTION         = '.oxd-userdropdown-link:has-text("Logout")'
    TOPBAR_ELEMENT        = '.oxd-topbar'

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = "https://opensource-demo.orangehrmlive.com/web/index.php/dashboard/index"

    # ------------------------------------------------------------------ #
    #  Actions
    # ------------------------------------------------------------------ #

    def open(self) -> "DashboardPage":
        """Navigate directly to the dashboard (requires active session)."""
        self.navigate(self.url)
        return self

    def click_user_dropdown(self) -> None:
        """Open the top-right user dropdown menu."""
        self.click(self.USER_DROPDOWN)

    def logout(self) -> None:
        """Click user dropdown then select Logout, and wait for redirect."""
        self.click_user_dropdown()
        # Wait for dropdown to open
        self.wait_for_selector(self.LOGOUT_OPTION, timeout=60000)
        self.click(self.LOGOUT_OPTION)
        # Wait for redirect to login page
        self.page.wait_for_url("**/auth/login", timeout=60000)

    def get_sidebar_items(self) -> list[str]:
        """Return a list of all sidebar navigation menu item texts."""
        # Wait for at least one item to be present before .all()
        try:
            self.wait_for_selector(self.SIDEBAR_MENU_ITEMS, timeout=10000)
        except Exception:
            return []
        items = self.page.locator(self.SIDEBAR_MENU_ITEMS).all()
        return [item.inner_text().strip() for item in items]

    def get_widget_count(self) -> int:
        """Return the number of dashboard widgets visible."""
        try:
            self.wait_for_selector(self.WIDGET_CONTAINER, timeout=10000)
            return self.page.locator(self.WIDGET_CONTAINER).count()
        except Exception:
            return 0

    # ------------------------------------------------------------------ #
    #  Getters / State Checks
    # ------------------------------------------------------------------ #

    def get_dashboard_title(self) -> str:
        """Return the breadcrumb title text (should be 'Dashboard')."""
        self.wait_for_selector(self.DASHBOARD_TITLE, timeout=10000)
        return self.get_text(self.DASHBOARD_TITLE)

    def get_logged_in_username(self) -> str:
        """Return the displayed username from the top-right dropdown."""
        self.wait_for_selector(self.USER_DROPDOWN_NAME, timeout=10000)
        return self.get_text(self.USER_DROPDOWN_NAME)

    def is_dashboard_loaded(self) -> bool:
        """
        Return True if the dashboard has fully loaded.
        Checks for the topbar (primary indicator of successful login + render).
        Widgets are lazy-loaded so we don't gate on them here.
        """
        try:
            self.wait_for_selector(self.TOPBAR_ELEMENT, timeout=60000)
            return self.is_visible(self.TOPBAR_ELEMENT)
        except Exception:
            return False

    def is_quick_launch_visible(self) -> bool:
        """Return True if the Quick Launch widget is visible (waits for it)."""
        try:
            self.wait_for_selector(self.QUICK_LAUNCH_WIDGET, timeout=10000)
            return self.is_visible(self.QUICK_LAUNCH_WIDGET)
        except Exception:
            return False

    def is_sidebar_visible(self) -> bool:
        """Return True if the sidebar navigation is visible."""
        try:
            self.wait_for_selector(self.SIDEBAR_MENU, timeout=10000)
            return self.is_visible(self.SIDEBAR_MENU)
        except Exception:
            return False
