"""
pages/base_page.py
------------------
BasePage: A parent class that all page objects inherit from.

Why this exists:
  Every page needs the same basic operations — waiting for elements,
  clicking, typing, taking screenshots. Instead of duplicating this
  code in every page class, we put it here once and inherit it.
  This is the core of the Page Object Model pattern.
"""

from playwright.sync_api import Page, expect
import os


class BasePage:
    """
    Base class for all Page Object Models.
    Contains shared, reusable browser interaction methods.
    """

    def __init__(self, page: Page):
        """
        Args:
            page: The Playwright Page object (the browser tab instance)
        """
        self.page = page

    # ------------------------------------------------------------------ #
    #  Navigation
    # ------------------------------------------------------------------ #

    def navigate(self, url: str) -> None:
        """Navigate to a URL and wait for the page to fully load."""
        self.page.goto(url, wait_until="load")

    def get_current_url(self) -> str:
        """Return the current page URL."""
        return self.page.url

    def get_title(self) -> str:
        """Return the current page title."""
        return self.page.title()

    # ------------------------------------------------------------------ #
    #  Element Interactions
    # ------------------------------------------------------------------ #

    def click(self, selector: str, timeout: int = 60000) -> None:
        """Click an element. Waits up to `timeout` ms for it to appear."""
        self.page.locator(selector).click(timeout=timeout)

    def fill(self, selector: str, text: str) -> None:
        """Clear a field and type text into it."""
        self.page.locator(selector).fill(text)

    def get_text(self, selector: str) -> str:
        """Return the visible text content of an element."""
        return self.page.locator(selector).inner_text()

    def is_visible(self, selector: str) -> bool:
        """Return True if the element is visible on the page."""
        return self.page.locator(selector).is_visible()

    def wait_for_selector(self, selector: str, timeout: int = 60000) -> None:
        """Wait until an element appears in the DOM."""
        self.page.wait_for_selector(selector, timeout=timeout)

    def wait_for_url(self, url_pattern: str, timeout: int = 60000) -> None:
        """Wait until the URL matches a pattern (string or regex)."""
        self.page.wait_for_url(url_pattern, timeout=timeout)

    # ------------------------------------------------------------------ #
    #  Assertions (wrappers around Playwright's expect())
    # ------------------------------------------------------------------ #

    def expect_visible(self, selector: str) -> None:
        """Assert that an element is visible."""
        expect(self.page.locator(selector)).to_be_visible()

    def expect_text(self, selector: str, text: str) -> None:
        """Assert that an element contains specific text."""
        expect(self.page.locator(selector)).to_contain_text(text)

    def expect_url_contains(self, fragment: str) -> None:
        """Assert that the current URL contains a given substring."""
        expect(self.page).to_have_url(
            # Use regex pattern to do a 'contains' check
            __import__("re").compile(f".*{__import__('re').escape(fragment)}.*")
        )

    # ------------------------------------------------------------------ #
    #  Screenshots
    # ------------------------------------------------------------------ #

    def take_screenshot(self, filename: str) -> str:
        """
        Take a screenshot and save it to reports/screenshots/.
        Returns the full path to the saved file.
        """
        os.makedirs("reports/screenshots", exist_ok=True)
        path = f"reports/screenshots/{filename}.png"
        self.page.screenshot(path=path, full_page=True)
        return path
