import allure
from playwright.sync_api import expect

# Date format expected by the mnys-custom-datepicker (DD/MM/YYYY)
FROM_DATE_DISPLAY = "31/03/2026"
TO_DATE_DISPLAY = "01/04/2026"


@allure.epic("MAS Website")
@allure.feature("News Page")
@allure.story("Sort By Date Ascending")
@allure.title("TC-01: Search 'speeches' then sort by Date Ascending")
@allure.severity(allure.severity_level.CRITICAL)
def test_search_speeches_and_sort_date_ascending(news_page):
    page = news_page.page

    with allure.step("Search for 'speeches' on the News page"):
        news_page.search("speeches")
        allure.attach(page.screenshot(full_page=True), name="search_results",
                      attachment_type=allure.attachment_type.PNG)
        news_page.take_screenshot("tc01_search_results")

    with allure.step("Locate and verify the Sort By dropdown"):
        expect(news_page.sort_select).to_be_visible(timeout=15_000)
        expect(news_page.sort_select).to_be_enabled()
        news_page.sort_select.scroll_into_view_if_needed()
        news_page.take_screenshot("tc01_dropdown_visible")

    with allure.step("Discover available sort options"):
        values, labels = news_page.sort_options()
        allure.attach(
            "\n".join(f"{v} — {l}" for v, l in zip(values, labels)),
            name="sort_options",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("Resolve Date Ascending option value"):
        target_value = news_page.resolve_date_ascending_value()
        assert target_value is not None, (
            f"Could not find a 'Date Ascending' option.\n"
            f"Available values : {values}\n"
            f"Available labels : {labels}"
        )

    with allure.step(f"Select Date Ascending"):
        news_page.select_sort_option(target_value)
        allure.attach(page.screenshot(full_page=True), name="date_ascending_selected",
                      attachment_type=allure.attachment_type.PNG)
        news_page.take_screenshot("tc01_date_ascending_selected")

    with allure.step("Assert dropdown reflects the Date Ascending selection"):
        expect(news_page.sort_select).to_have_value(target_value)


@allure.epic("MAS Website")
@allure.feature("News Page")
@allure.story("Sort By Date Ascending")
@allure.title("TC-02: Sort dropdown contains date and relevance options")
@allure.severity(allure.severity_level.NORMAL)
def test_sort_dropdown_contains_date_and_relevance_options(news_page):
    with allure.step("Search for 'speeches' on the News page"):
        news_page.search("speeches")

    with allure.step("Read all sort dropdown option labels"):
        expect(news_page.sort_select).to_be_visible(timeout=15_000)
        _, labels = news_page.sort_options()
        labels = [l.lower() for l in labels]
        allure.attach(str(labels), name="option_labels", attachment_type=allure.attachment_type.TEXT)

    with allure.step("Assert date/relevance options are present"):
        has_date = any("date" in lbl for lbl in labels)
        has_relevance = any(
            kw in lbl for lbl in labels
            for kw in ("relev", "recent", "latest", "newest", "oldest", "asc", "desc")
        )
        assert has_date or has_relevance, (
            f"Sort dropdown missing expected options. Found: {labels}"
        )

    news_page.sort_select.scroll_into_view_if_needed()
    news_page.take_screenshot("tc02_dropdown_options")


@allure.epic("MAS Website")
@allure.feature("News Page")
@allure.story("Sort By Date Ascending")
@allure.title("TC-03: Selecting Date Ascending triggers a network request")
@allure.severity(allure.severity_level.NORMAL)
def test_sort_date_ascending_triggers_network_request(news_page):
    import pytest
    page = news_page.page

    with allure.step("Search for 'speeches' on the News page"):
        news_page.search("speeches")

    with allure.step("Resolve Date Ascending value"):
        expect(news_page.sort_select).to_be_visible(timeout=15_000)
        target_value = news_page.resolve_date_ascending_value()
        if target_value is None:
            _, labels = news_page.sort_options()
            pytest.skip(f"Date Ascending option not found. Options: {labels}")

    with allure.step("Select Date Ascending and capture network requests"):
        requests_made: list[str] = []
        page.on("request", lambda req: requests_made.append(req.url))
        news_page.select_sort_option(target_value)
        news_page.take_screenshot("tc03_after_sort_selected")

    with allure.step("Assert at least one network request was fired"):
        allure.attach(
            "\n".join(requests_made[:20]),
            name="network_requests",
            attachment_type=allure.attachment_type.TEXT,
        )
        assert len(requests_made) > 0, (
            "No network requests fired after selecting Date Ascending — "
            "the sort may not be working."
        )


@allure.epic("MAS Website")
@allure.feature("News Page")
@allure.story("Sort By Date Ascending")
@allure.title("TC-04: Sort dropdown value changes to Date Ascending")
@allure.severity(allure.severity_level.NORMAL)
def test_sort_value_changes_to_date_ascending(news_page):
    import pytest

    with allure.step("Search for 'speeches' on the News page"):
        news_page.search("speeches")

    with allure.step("Record default sort value and resolve Date Ascending"):
        expect(news_page.sort_select).to_be_visible(timeout=15_000)
        default_value = news_page.sort_select.evaluate("el => el.value")
        allure.attach(default_value, name="default_sort_value", attachment_type=allure.attachment_type.TEXT)
        values, labels = news_page.sort_options()
        target_value = news_page.resolve_date_ascending_value()
        if target_value is None:
            pytest.skip(f"Date Ascending option not found. Options: {labels}")

    with allure.step("Switch away from Date Ascending if it is already selected"):
        if target_value == default_value:
            other = next((v for v in values if v != target_value and v), None)
            if other:
                news_page.select_sort_option(other)

    with allure.step("Select Date Ascending"):
        news_page.select_sort_option(target_value)
        news_page.take_screenshot("tc04_date_ascending_selected")

    with allure.step("Assert dropdown now shows Date Ascending"):
        expect(news_page.sort_select).to_have_value(target_value)


@allure.epic("MAS Website")
@allure.feature("News Page")
@allure.story("Custom Date Range Filter")
@allure.title(f"TC-05: Custom date range filter ({FROM_DATE_DISPLAY} – {TO_DATE_DISPLAY})")
@allure.severity(allure.severity_level.CRITICAL)
def test_custom_date_range_filter(news_page):
    with allure.step("Search for 'speeches' on the News page"):
        news_page.search("speeches")

    with allure.step("Click the Custom date radio button"):
        expect(news_page.custom_date_radio_label).to_be_visible(timeout=15_000)
        news_page.custom_date_radio_label.scroll_into_view_if_needed()
        news_page.take_screenshot("tc05_before_custom_click")
        news_page.select_custom_date_filter()
        news_page.take_screenshot("tc05_custom_radio_selected")

    with allure.step(f"Set date range {FROM_DATE_DISPLAY} – {TO_DATE_DISPLAY}"):
        expect(news_page.date_inputs.first).to_be_visible(timeout=10_000)
        news_page.set_custom_date_range(FROM_DATE_DISPLAY, TO_DATE_DISPLAY)
        news_page.take_screenshot("tc05_dates_filled")

    with allure.step("Click Apply and wait for filtered results"):
        news_page.apply_filters()
        news_page.take_screenshot("tc05_results_after_apply")

    with allure.step("Assert results container is visible after filter applied"):
        expect(news_page.results_container).to_be_visible(timeout=15_000)
        news_page.take_screenshot("tc05_final_state")
