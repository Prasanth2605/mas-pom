"""Smoke tests: every page loads and shows its heading."""
import allure
import pytest
from playwright.sync_api import expect


@allure.epic("MAS Website")
@allure.feature("Home")
@allure.title("Home page loads")
def test_home_loads(home_page):
    with allure.step("Open the home page"):
        home_page.open()
    with allure.step("Verify the home page logo is visible"):
        assert home_page.is_loaded()


@allure.epic("MAS Website")
@pytest.mark.parametrize("fixture_name,expected", [
    ("news_page", "News"),
    ("publications_page", "Publications"),
    ("investor_alert_page", "Investor Alert List"),
    ("qds_page", "Qualifying Debt Securities"),
    ("regulations_page", "Regulations and Guidance"),
])
def test_page_heading(request, fixture_name, expected):
    allure.dynamic.feature(expected)
    allure.dynamic.title(f"{expected} page loads and shows its heading")
    page_object = request.getfixturevalue(fixture_name)
    with allure.step(f"Open the {expected} page"):
        page_object.open()
    with allure.step(f"Verify the heading contains '{expected}'"):
        expect(page_object.main_heading).to_contain_text(expected, ignore_case=True)
