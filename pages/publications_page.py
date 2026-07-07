"""Publications listing page: /publications"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class PublicationsPage(BasePage):
    PATH = "/publications"

    def __init__(self, page: Page):
        super().__init__(page)
        self.keyword_input = page.get_by_role("textbox").first
        self.result_items = page.locator("main article, main [class*='card']")
        self.pagination = page.locator("[class*='pagination'], nav[aria-label*='pagination' i]")

    def search(self, keyword: str):
        self.keyword_input.fill(keyword)
        self.keyword_input.press("Enter")

    def result_count(self) -> int:
        return self.result_items.count()
