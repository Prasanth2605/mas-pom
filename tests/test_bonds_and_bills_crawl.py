"""Crawl every production URL in 'pages/Bonds and Bills', give tables and
charts time to finish rendering, and attach a timestamped full-page
screenshot of each to the Allure report."""
import hashlib
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import allure
import pytest

from pages.base_page import BasePage, SCREENSHOT_DIR

URLS_FILE = Path(__file__).parent.parent / "pages" / "Bonds and Bills"
URLS = [line.strip() for line in URLS_FILE.read_text().splitlines() if line.strip()]

# Extra fixed pause after networkidle, to let JS-rendered tables/charts
# (e.g. Highcharts, eservices.mas.gov.sg statistics grids) finish drawing.
CHART_RENDER_WAIT_MS = 5_000


def _slug(url: str) -> str:
    """Turn a URL into a short, filesystem-safe, human-readable name."""
    parsed = urlparse(url)
    path = parsed.path.strip("/").replace("/", "_") or "root"
    slug = re.sub(r"[^A-Za-z0-9_-]", "_", path)
    if parsed.query:
        slug += "_" + hashlib.sha1(url.encode()).hexdigest()[:8]
    return slug[:100]


@allure.epic("MAS Website")
@allure.feature("Bonds and Bills")
@pytest.mark.parametrize("url", URLS, ids=_slug)
def test_bonds_and_bills_page_capture(page, url):
    allure.dynamic.title(url)
    name = _slug(url)

    with allure.step(f"Open {url}"):
        # The MAS ELB intermittently returns a bare 500 under load; retry a
        # couple of times before accepting the response (same as BasePage.open).
        response = page.goto(url, wait_until="domcontentloaded")
        for _ in range(4):
            if response is not None and response.status < 500:
                break
            page.wait_for_timeout(2000)
            response = page.goto(url, wait_until="domcontentloaded")

    with allure.step("Wait for tables and charts to render"):
        try:
            page.wait_for_load_state("networkidle", timeout=30_000)
        except Exception:
            pass
        page.wait_for_timeout(CHART_RENDER_WAIT_MS)

    with allure.step("Capture timestamped screenshot"):
        now = datetime.now()
        stamped = BasePage.stamp_timestamp_bytes(page.screenshot(full_page=True), now)
        Path(SCREENSHOT_DIR).mkdir(exist_ok=True)
        out_path = Path(SCREENSHOT_DIR) / f"{name}_{now.strftime('%Y%m%d_%H%M%S')}.png"
        out_path.write_bytes(stamped)
        allure.attach(stamped, name=name, attachment_type=allure.attachment_type.PNG)

    status = response.status if response is not None else None
    assert status is not None and status < 500, f"{url} returned status {status}"
