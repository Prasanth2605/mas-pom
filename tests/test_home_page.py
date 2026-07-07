"""Home page content checks: logo and key homepage sections."""
import allure
from playwright.sync_api import expect


@allure.epic("MAS Website")
@allure.feature("Home Page")
class TestHomePage:

    @allure.story("Branding")
    @allure.title("MAS logo is visible on the home page")
    def test_logo_is_visible(self, home_page):
        with allure.step("Open home page"):
            home_page.open()

        with allure.step("Verify MAS logo is visible"):
            expect(home_page.logo).to_be_visible()

        self._attach_screenshot(home_page, "home_logo")

    @allure.story("Homepage sections")
    @allure.title("Latest news, latest publications and upcoming releases are visible")
    def test_key_sections_are_visible(self, home_page):
        with allure.step("Open home page"):
            home_page.open()

        with allure.step("Verify 'Latest News' section is visible"):
            expect(home_page.latest_news_section).to_be_visible()

        with allure.step("Verify 'Latest Publications' section is visible"):
            expect(home_page.latest_publications_section).to_be_visible()

        with allure.step("Verify 'Upcoming Releases' section is visible"):
            expect(home_page.upcoming_releases_section).to_be_visible()

        self._attach_screenshot(home_page, "home_sections")

    @staticmethod
    def _attach_screenshot(home_page, name: str):
        with allure.step(f"Take timestamped screenshot: {name}"):
            path = home_page.take_screenshot(name)
            allure.attach.file(
                path,
                name=name,
                attachment_type=allure.attachment_type.PNG,
            )
