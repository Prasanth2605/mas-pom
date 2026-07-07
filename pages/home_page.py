"""Home page: https://<base>/"""
from playwright.sync_api import Page
from pages.base_page import BasePage


class HomePage(BasePage):
    PATH = "/"

    def __init__(self, page: Page):
        super().__init__(page)
        self.logo = page.get_by_role("link", name="Monetary Authority of Singapore").first
        self.hero_section = page.locator("main section").first
        self.latest_news_links = page.locator("main").get_by_role("link")

        # Homepage content sections
        self.latest_news_section = page.get_by_role("heading", name="Latest News")
        self.latest_publications_section = page.get_by_role("heading", name="Latest Publications")
        self.upcoming_releases_section = page.get_by_role("heading", name="Upcoming Releases")

    def is_loaded(self) -> bool:
        return self.logo.is_visible()
