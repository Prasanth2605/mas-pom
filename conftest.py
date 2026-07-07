from datetime import datetime

import allure
import pytest
from pages.base_page import BasePage
from pages.home_page import HomePage
from pages.news_page import NewsPage
from pages.publications_page import PublicationsPage
from pages.investor_alert_list_page import InvestorAlertListPage
from pages.qds_enquiry_page import QdsEnquiryPage
from pages.regulations_guidance_page import RegulationsGuidancePage
from pages.guided_answer_page import GuidedAnswerPage


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    """The ELB hostname doesn't match its TLS cert — ignore HTTPS errors."""
    return {**browser_context_args, "ignore_https_errors": True}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Attach a full-page screenshot of the final page state to every test's
    Allure result, pass or fail, so the report shows what each MAS-POM page
    actually looked like. The screenshot is watermarked with its capture
    date/time so every scenario in the report carries a timestamp."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return
    page = item.funcargs.get("page")
    if page is None:
        return
    try:
        now = datetime.now()
        stamped = BasePage.stamp_timestamp_bytes(page.screenshot(full_page=True), now)
        allure.attach(
            stamped,
            name=f"{item.name}-final-state-{now.strftime('%Y%m%d_%H%M%S')}",
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception:
        pass


@pytest.fixture
def home_page(page):
    return HomePage(page)

@pytest.fixture
def news_page(page):
    return NewsPage(page)

@pytest.fixture
def publications_page(page):
    return PublicationsPage(page)

@pytest.fixture
def investor_alert_page(page):
    return InvestorAlertListPage(page)

@pytest.fixture
def qds_page(page):
    return QdsEnquiryPage(page)

@pytest.fixture
def regulations_page(page):
    return RegulationsGuidancePage(page)

@pytest.fixture
def guided_answer_page(page):
    return GuidedAnswerPage(page)
