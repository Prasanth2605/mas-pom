"""API check: the QDS search endpoint responds 200 with valid JSON.

Akamai's bot detection on mas.gov.sg serves a "Maintenance" page to
headless browsers regardless of status code, but lets headed browsers
through with the real response (whose content-type header is inconsistently
reported as text/plain rather than application/json). So this test runs
headed and validates the body content rather than the content-type header.
"""
import json

import allure
import pytest

from config import BASE_URL
from pages.base_page import BasePage

API_PATH = "/api/v1/qdssearch?rows=1&start=0&q="


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    return {**browser_type_launch_args, "headless": False}


@allure.epic("MAS Website")
@allure.feature("QDS Search API")
@allure.title("QDS search API returns 200 with JSON results")
@allure.severity(allure.severity_level.CRITICAL)
def test_qds_search_api_returns_200(page):
    api_url = f"{BASE_URL}{API_PATH}"

    with allure.step(f"Call {api_url}"):
        response = page.request.get(api_url, headers={"Accept": "application/json"})
        allure.attach(str(response.status), name="Status Code", attachment_type=allure.attachment_type.TEXT)

    with allure.step("Capture a screenshot with the HTTP status watermarked on it"):
        page.goto(api_url, wait_until="domcontentloaded")
        label = f"HTTP {response.status} - {api_url}"
        stamped = BasePage.stamp_label_bytes(page.screenshot(full_page=True), label)
        allure.attach(stamped, name="API response screenshot", attachment_type=allure.attachment_type.PNG)

    with allure.step("Verify HTTP 200 response"):
        assert response.status == 200, f"Expected 200, got {response.status}"

    with allure.step("Verify the response is JSON, not a maintenance page"):
        try:
            data = response.json()
        except ValueError:
            pytest.fail(f"Response body is not valid JSON:\n{response.text()[:500]}")

    with allure.step("Verify search results are present"):
        allure.attach(json.dumps(data, indent=2), name="API Response", attachment_type=allure.attachment_type.JSON)
        docs = data["response"]["docs"]
        assert isinstance(docs, list), "docs is not a list"
        assert len(docs) > 0, "docs is empty"
