"""Qualifying Debt Securities Enquiry System: /qualifying-debt-securities-enquiry-system"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class QdsEnquiryPage(BasePage):
    PATH = "/qualifying-debt-securities-enquiry-system"

    def __init__(self, page: Page):
        super().__init__(page)
        self.issuer_input = page.get_by_role("textbox").first
        self.search_button = page.get_by_role("button", name="Search").first
        self.results_table = page.locator("main table").first
        self.result_rows = page.locator("main table tbody tr")

    def search_issuer(self, issuer: str):
        self.issuer_input.fill(issuer)
        self.search_button.click()

    def row_count(self) -> int:
        return self.result_rows.count()
