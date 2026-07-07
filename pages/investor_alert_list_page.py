"""Investor Alert List page: /investor-alert-list"""
import re

from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from pages.base_page import BasePage


class InvestorAlertListPage(BasePage):
    PATH = "/investor-alert-list"

    def __init__(self, page: Page):
        super().__init__(page)
        self.search_input = page.get_by_placeholder("Search Entity")
        self.search_button = page.locator(".ola-search-button")
        # Type-ahead suggestions dropdown under the search box
        self.suggestions_box = page.locator("#react-autowhatever-1")
        self.suggestion_items = page.locator("#react-autowhatever-1 li[role='option']")

        # Date filter panel (visible directly on desktop; behind "Refine search" on mobile)
        self.filters_toggle = page.locator(".mas-search-filters-toggle").first
        self.filter_this_year = page.locator("input[id='filter_This Year']")
        self.filter_last_year = page.locator("input[id='filter_Last Year']")
        self.filter_last_3_years = page.locator("input[id='filter_Last 3 Years']")
        self.filter_custom_date = page.locator("#filter_custom_date")
        self.custom_date_from = page.locator(".date-left input.mnys-custom-datepicker")
        self.custom_date_to = page.locator(".date-right input.mnys-custom-datepicker")
        self.apply_filters_button = page.locator("button:has(.js-mas-search-filters-apply)")

        # Alert entries: table rows or result cards depending on render
        self.results_table = page.locator("main table").first
        self.result_rows = page.locator("main table tbody tr")
        self.result_items = page.locator("main article, main [class*='card'], main li[class*='result']")
        self.no_results_message = page.get_by_text("No results", exact=False)

    def search_entity(self, name: str):
        self.search_input.fill(name)
        self.search_input.press("Enter")

    def type_entity_keyword(self, name: str):
        """Type into the search box (character by character) to trigger suggestions."""
        self.search_input.click()
        self.search_input.fill("")
        self.search_input.type(name, delay=100)

    def wait_for_suggestions(self, timeout: int = 3000):
        """The dropdown only opens once the debounced suggest lookup returns a
        match, so a keyword with no matches never shows it. Wait for the
        lookup to settle either way rather than asserting visibility."""
        try:
            self.suggestions_box.wait_for(state="visible", timeout=timeout)
        except PlaywrightTimeoutError:
            pass
        self.page.wait_for_timeout(500)

    def clear_search(self):
        """Clearing the box alone doesn't drop the active keyword filter —
        it only resets on the next submit."""
        self.search_input.fill("")
        self.search_input.press("Enter")
        self.page.wait_for_load_state("networkidle")

    def select_custom_date_filter(self):
        """The filter panel re-hydrates after a search reload, so wait for it
        rather than trusting an immediate visibility check."""
        try:
            self.filter_custom_date.wait_for(state="visible", timeout=5000)
        except PlaywrightTimeoutError:
            self.filters_toggle.click()
            self.filter_custom_date.wait_for(state="visible", timeout=5000)
        self.filter_custom_date.check(force=True)

    def set_custom_date_range(self, from_day: int, from_month: str, from_year: int,
                               to_day: int, to_month: str, to_year: int):
        self._pick_date(self.custom_date_from, from_day, from_month, from_year)
        self._pick_date(self.custom_date_to, to_day, to_month, to_year)

    def apply_filters(self):
        """Desktop applies date filters immediately on selection; the Apply
        button only exists inside the mobile filter drawer."""
        if self.apply_filters_button.is_visible():
            self.apply_filters_button.click()

    def _pick_date(self, date_input, day: int, month_name: str, year: int):
        date_input.click()
        popup = self.page.locator(".react-datepicker").first
        popup.locator(".react-datepicker__month-select").select_option(label=month_name)
        popup.locator(".react-datepicker__year-select").select_option(str(year))
        day_cell = popup.get_by_role("gridcell", name=re.compile(rf"{month_name} {day}\w\w, {year}"))
        day_cell.click()

    def row_count(self) -> int:
        return self.result_rows.count() or self.result_items.count()

    def entity_names(self) -> list[str]:
        rows = self.result_rows if self.result_rows.count() else self.result_items
        return rows.all_inner_texts()
