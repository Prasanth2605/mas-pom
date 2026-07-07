"""Shared behaviour for all MAS pages: navigation, header, search."""
import io
import os
from datetime import datetime

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import Page
from config import BASE_URL

# Full-page screenshots of long statistics tables can run to hundreds of
# thousands of pixels tall; these are our own trusted captures, not
# untrusted uploads, so Pillow's decompression-bomb guard is unnecessary.
Image.MAX_IMAGE_PIXELS = None

SCREENSHOT_DIR = "screenshots"


class BasePage:
    PATH = "/"  # override in subclasses

    def __init__(self, page: Page):
        self.page = page
        # Global elements present on every page
        self.header = page.locator("header")
        self.footer = page.locator("footer")
        self.main_heading = page.locator("main h1").first
        self.search_button = page.get_by_role("button", name="Search")
        self.nav = page.get_by_role("navigation").first

    def open(self):
        """The staging ELB intermittently returns a bare 500 under load;
        retry a couple of times before accepting the response."""
        url = f"{BASE_URL}{self.PATH}"
        response = self.page.goto(url, wait_until="domcontentloaded")
        for _ in range(4):
            if response is not None and response.status < 500:
                break
            self.page.wait_for_timeout(2000)
            response = self.page.goto(url, wait_until="domcontentloaded")
        return self

    def take_screenshot(self, name: str = "screenshot") -> str:
        """Save a full-page screenshot as '<name>_<timestamp>.png', with the
        capture date/time stamped onto the image, and return its path."""
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        now = datetime.now()
        path = os.path.join(SCREENSHOT_DIR, f"{name}_{now.strftime('%Y%m%d_%H%M%S')}.png")
        stamped = self.stamp_timestamp_bytes(self.page.screenshot(full_page=True), now)
        with open(path, "wb") as f:
            f.write(stamped)
        return path

    @staticmethod
    def stamp_timestamp_bytes(png_bytes: bytes, when: datetime | None = None) -> bytes:
        """Burn a visible date/time watermark into the bottom-right corner of a
        PNG's bytes and return the stamped PNG bytes. Used both for screenshots
        saved to disk and for screenshots attached straight to Allure."""
        when = when or datetime.now()
        label = when.strftime("%d-%m-%Y %H:%M:%S")
        image = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        draw = ImageDraw.Draw(image)
        try:
            font = ImageFont.truetype("arial.ttf", 22)
        except OSError:
            font = ImageFont.load_default()

        padding = 10
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        text_w, text_h = right - left, bottom - top
        box_x0 = image.width - text_w - padding * 2
        box_y0 = image.height - text_h - padding * 2
        draw.rectangle([box_x0, box_y0, image.width, image.height], fill=(0, 0, 0))
        draw.text((box_x0 + padding, box_y0 + padding // 2), label, fill=(255, 255, 0), font=font)

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()

    @staticmethod
    def stamp_label_bytes(png_bytes: bytes, label: str) -> bytes:
        """Burn an arbitrary text label into the top-left corner of a PNG's
        bytes and return the stamped PNG bytes."""
        image = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        draw = ImageDraw.Draw(image)
        try:
            font = ImageFont.truetype("arial.ttf", 22)
        except OSError:
            font = ImageFont.load_default()

        padding = 10
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        text_w, text_h = right - left, bottom - top
        draw.rectangle([0, 0, text_w + padding * 2, text_h + padding * 2], fill=(0, 0, 0))
        draw.text((padding, padding // 2), label, fill=(0, 255, 0), font=font)

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()

    def heading_text(self) -> str:
        return self.main_heading.inner_text()

    def open_nav_item(self, name: str):
        """Click a top-level navigation item by its visible text."""
        self.nav.get_by_role("link", name=name).first.click()
