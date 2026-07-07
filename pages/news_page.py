"""News page: /NEWS"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class NewsPage(BasePage):
    PATH = "/NEWS"

    # Possible option values the "Date Ascending" sort choice may carry —
    # tried in order if the visible label can't be matched.
    DATE_ASC_CANDIDATES = [
        "date_asc",
        "dateAsc",
        "date-asc",
        "asc",
        "oldest",
        "date_ascending",
    ]

    SEARCH_INPUT_XPATH  = "/html/body/div[1]/main/section[2]/div/div/div/div/div/div/div/div[1]/div[1]/div/div/div/div/input"
    SEARCH_BUTTON_XPATH = "/html/body/div[1]/main/section[2]/div/div/div/div/div/div/div/div[1]/div[1]/div/div/button"
    SORT_SELECT_XPATH   = "/html/body/div[1]/main/section[2]/div/div/div/div/div/div/div/div[3]/div/header/div[2]/div/select"
    RESULTS_XPATH       = "/html/body/div[1]/main/section[2]/div/div/div/div/div/div/div/div[3]"

    def __init__(self, page: Page):
        super().__init__(page)
        self.search_input = page.locator(f"xpath={self.SEARCH_INPUT_XPATH}")
        self.search_button = page.locator(f"xpath={self.SEARCH_BUTTON_XPATH}")
        self.sort_select = page.locator(f"xpath={self.SORT_SELECT_XPATH}")
        self.results_container = page.locator(f"xpath={self.RESULTS_XPATH}")

        # Custom date range filter panel
        self.custom_date_radio_label = page.locator("label[for='filter_custom_date']")
        self.date_inputs = page.locator("input.mnys-custom-datepicker")
        self.apply_filters_button = page.locator("button:has(.js-mas-search-filters-apply)")

    def search(self, term: str):
        """Open the News page, enter a search term, click Search, wait for results."""
        self.open()
        self.page.wait_for_load_state("networkidle", timeout=30_000)
        self.search_input.click()
        self.search_input.fill(term)
        self.search_button.click()
        self.page.wait_for_load_state("networkidle", timeout=30_000)

    def sort_options(self) -> tuple[list[str], list[str]]:
        """Return (values, labels) for every option in the Sort By dropdown."""
        options = self.sort_select.locator("option").all()
        values = [opt.get_attribute("value") or "" for opt in options]
        labels = [opt.text_content() or "" for opt in options]
        return values, labels

    def resolve_date_ascending_value(self) -> str | None:
        """Find the Sort By option value for 'Date Ascending' — by label first,
        falling back to known candidate values if the label doesn't match."""
        values, labels = self.sort_options()
        for label, value in zip(labels, values):
            if "date" in label.lower() and "asc" in label.lower():
                return value
        return next((c for c in self.DATE_ASC_CANDIDATES if c in values), None)

    def select_sort_option(self, value: str):
        self.sort_select.select_option(value=value)
        self.page.wait_for_load_state("networkidle", timeout=20_000)

    def select_custom_date_filter(self):
        self.custom_date_radio_label.click()
        self.page.wait_for_timeout(800)

    def set_custom_date_range(self, from_date: str, to_date: str):
        """Dates in the DD/MM/YYYY display format the datepicker expects."""
        from_input = self.date_inputs.nth(0)
        from_input.click(click_count=3)
        from_input.type(from_date)

        to_input = self.date_inputs.nth(1)
        to_input.click(click_count=3)
        to_input.type(to_date)

    def apply_filters(self):
        if self.apply_filters_button.is_visible():
            self.apply_filters_button.click()
        self.page.wait_for_timeout(2000)
        self.page.wait_for_load_state("networkidle", timeout=30_000)
