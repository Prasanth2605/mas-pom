import allure
from playwright.sync_api import expect


@allure.epic("MAS Website")
@allure.feature("Investor Alert List")
@allure.title("Search by entity keyword returns results")
def test_search_returns_results(investor_alert_page):
    with allure.step("Open the Investor Alert List page"):
        investor_alert_page.open()
    with allure.step("Search for 'capital'"):
        investor_alert_page.search_entity("capital")
        investor_alert_page.page.wait_for_load_state("networkidle")
    with allure.step("Verify at least one result is returned"):
        assert investor_alert_page.row_count() > 0


@allure.epic("MAS Website")
@allure.feature("Investor Alert List")
@allure.title("Search by a non-existent keyword shows no results")
def test_search_no_results(investor_alert_page):
    with allure.step("Open the Investor Alert List page"):
        investor_alert_page.open()
    with allure.step("Search for a keyword with no matches"):
        investor_alert_page.search_entity("zzzznonexistententity123")
        investor_alert_page.page.wait_for_load_state("networkidle")
    with allure.step("Verify the 'no results' message is shown"):
        expect(investor_alert_page.no_results_message.first).to_be_visible()


@allure.epic("MAS Website")
@allure.feature("Investor Alert List")
@allure.title("Search suggestions and custom date range filter")
@allure.description(
    "1) Type 'BOSS' into the search box, wait for suggestions, screenshot, then search.\n"
    "2) Clear the keyword, switch to a custom date range (27 Feb 2026 - 30 Mar 2026), "
    "apply, and screenshot."
)
def test_search_suggestions_and_custom_date_filter(investor_alert_page):
    page = investor_alert_page.page

    with allure.step("Open the Investor Alert List page"):
        investor_alert_page.open()

    with allure.step("Type 'BOSS' into the search box and wait for suggestions"):
        investor_alert_page.type_entity_keyword("BOSS")
        investor_alert_page.wait_for_suggestions()
        allure.attach(page.screenshot(full_page=True), name="search_suggestions",
                      attachment_type=allure.attachment_type.PNG)
        investor_alert_page.take_screenshot("investor_alert_search_suggestions")

    with allure.step("Click search"):
        investor_alert_page.search_button.click()
        page.wait_for_load_state("networkidle")

    with allure.step("Clear the keyword"):
        investor_alert_page.clear_search()

    with allure.step("Select the custom date range 27 Feb 2026 - 30 Mar 2026"):
        investor_alert_page.select_custom_date_filter()
        investor_alert_page.set_custom_date_range(27, "February", 2026, 30, "March", 2026)
        investor_alert_page.apply_filters()
        page.wait_for_load_state("networkidle")
        allure.attach(page.screenshot(full_page=True), name="custom_date_filter",
                      attachment_type=allure.attachment_type.PNG)
        investor_alert_page.take_screenshot("investor_alert_custom_date_filter")
