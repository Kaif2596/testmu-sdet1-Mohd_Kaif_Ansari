"""
pages/login_page.py
-------------------
LoginPage: Page Object Model for the OrangeHRM Login page.

URL: https://opensource-demo.orangehrmlive.com/web/index.php/auth/login

This class encapsulates every interaction with the login page.
Tests import this class and call its methods — they never deal
with raw CSS selectors directly.
"""

from pages.base_page import BasePage
from playwright.sync_api import Page


class LoginPage(BasePage):
    """
    Page Object for the OrangeHRM Login page.
    Inherits all shared methods from BasePage.
    """

    # ------------------------------------------------------------------ #
    #  Selectors — all locators for this page in one place.
    #  If the UI changes, you only update this section, not every test.
    # ------------------------------------------------------------------ #
    USERNAME_INPUT    = 'input[name="username"]'
    PASSWORD_INPUT    = 'input[name="password"]'
    LOGIN_BUTTON      = 'button[type="submit"]'
    ERROR_MESSAGE     = '.oxd-alert-content-text'
    FORGOT_PASSWORD   = '.orangehrm-login-forgot > p'
    RESET_EMAIL_INPUT = 'input[name="username"]'
    RESET_SUBMIT_BTN  = 'button[type="submit"]'
    RESET_SUCCESS_MSG = '.orangehrm-card-container p'
    PAGE_TITLE        = '.orangehrm-login-title'

    def __init__(self, page: Page):
        super().__init__(page)
        self.url = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"

    # ------------------------------------------------------------------ #
    #  Actions
    # ------------------------------------------------------------------ #

    def open(self) -> "LoginPage":
        """Navigate to the login page."""
        self.navigate(self.url)
        return self

    def enter_username(self, username: str) -> "LoginPage":
        """Type into the username field."""
        self.fill(self.USERNAME_INPUT, username)
        return self

    def enter_password(self, password: str) -> "LoginPage":
        """Type into the password field."""
        self.fill(self.PASSWORD_INPUT, password)
        return self

    def click_login(self) -> None:
        """Click the Login button."""
        self.click(self.LOGIN_BUTTON)

    def login(self, username: str, password: str) -> None:
        """
        Complete login flow: fill credentials and submit.
        This is the main method tests will call.
        """
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def click_forgot_password(self) -> None:
        """Click the 'Forgot your password?' link."""
        self.click(self.FORGOT_PASSWORD)

    def submit_password_reset(self, email: str) -> None:
        """Fill and submit the password reset form."""
        self.fill(self.RESET_EMAIL_INPUT, email)
        self.click(self.RESET_SUBMIT_BTN)

    # ------------------------------------------------------------------ #
    #  Getters — read data from the page
    # ------------------------------------------------------------------ #

    def get_error_message(self) -> str:
        """Return the text of the login error alert."""
        self.wait_for_selector(self.ERROR_MESSAGE)
        return self.get_text(self.ERROR_MESSAGE)

    def get_reset_success_message(self) -> str:
        """Return the text shown after submitting the password reset."""
        self.wait_for_selector(self.RESET_SUCCESS_MSG)
        return self.get_text(self.RESET_SUCCESS_MSG)

    def is_error_displayed(self) -> bool:
        """Return True if an error message is visible."""
        return self.is_visible(self.ERROR_MESSAGE)

    def is_login_page(self) -> bool:
        """Return True if we are currently on the login page."""
        return self.is_visible(self.LOGIN_BUTTON)
