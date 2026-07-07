"""Contact Us guided enquiry form: /contact-us"""
import re

from playwright.sync_api import Page, expect
from pages.base_page import BasePage


class GuidedAnswerPage(BasePage):
    PATH = "/contact-us"

    SEL_START_ENQUIRY = ".mas-btn"
    SEL_Q1_OPTION_LABELS = ".smartform_radio_input_label.guided-label"
    SEL_CONTINUE_COMMON = ".mas-app-enquiries__continue.mas-btn.mas-btn--secondary"
    SEL_YES_BINARY = ".mas-radio-binary-label"
    SEL_DISABLED_OVERLAY = ".QuestionCard_card_disabled__jI-n7"

    XPATH_Q2_CONTINUE = "/html/body/div[1]/main/section[2]/div/div/div[2]/div/div[2]/div/div/div[2]/div/button"
    XPATH_Q3_NO = "/html/body/div[1]/main/section[2]/div/div/div[2]/div/div[2]/div/div/div[3]/div/div[4]/div/div/div/div[1]/label"
    XPATH_Q3_CONTINUE = "/html/body/div[1]/main/section[2]/div/div/div[2]/div/div[2]/div/div/div[3]/div/button"

    def __init__(self, page: Page):
        super().__init__(page)
        self.start_enquiry_button = page.locator(self.SEL_START_ENQUIRY).filter(
            has_text=re.compile(r"start\s+your\s+enquiry", re.I)
        ).first
        self.q1_heading = page.locator("text=How can we help you today?").first
        self.q1_dispute_option = page.locator(self.SEL_Q1_OPTION_LABELS).filter(
            has_text="I have a dispute with a financial institution"
        ).first
        self.q1_continue_button = page.locator(self.SEL_CONTINUE_COMMON).first

        self.q2_heading = page.locator("text=/regulated by MAS/i").first
        self.q2_yes_option = page.locator(self.SEL_YES_BINARY).filter(
            has_text=re.compile(r"^YES$", re.I)
        ).first
        self.q2_continue_button = page.locator(f"xpath={self.XPATH_Q2_CONTINUE}")

        self.q3_heading = page.locator("text=/approached the financial institution/i").first
        self.q3_no_option = page.locator(f"xpath={self.XPATH_Q3_NO}")
        self.q3_continue_button = page.locator(f"xpath={self.XPATH_Q3_CONTINUE}")

        self.disabled_overlay = page.locator(self.SEL_DISABLED_OVERLAY)

    def _wait_overlay_to_clear(self, timeout: int = 30000):
        try:
            expect(self.disabled_overlay).to_be_hidden(timeout=timeout)
        except Exception:
            pass

    def _wait_until_clickable(self, locator, timeout: int = 30000):
        locator.wait_for(state="visible", timeout=timeout)
        locator.scroll_into_view_if_needed()
        try:
            expect(locator).to_be_enabled(timeout=timeout)
        except Exception:
            pass

    def _click_safe(self, locator, timeout: int = 30000):
        """The question card overlays briefly re-enable/disable between steps
        of the guided form, so retry once with a force-click if the first
        attempt lands mid-transition."""
        self._wait_overlay_to_clear(timeout=timeout)
        self._wait_until_clickable(locator, timeout=timeout)
        try:
            locator.click(timeout=timeout)
        except Exception:
            self.page.wait_for_timeout(300)
            self._wait_overlay_to_clear(timeout=timeout)
            self._wait_until_clickable(locator, timeout=timeout)
            locator.click(timeout=timeout, force=True)

    def start_enquiry(self):
        self._click_safe(self.start_enquiry_button)
        self.page.wait_for_load_state("networkidle")

    def wait_for_question_one(self, timeout: int = 30000):
        expect(self.q1_heading).to_be_visible(timeout=timeout)

    def select_dispute_option(self):
        self._click_safe(self.q1_dispute_option)

    def continue_from_question_one(self):
        self._click_safe(self.q1_continue_button)
        self.page.wait_for_load_state("networkidle")

    def wait_for_question_two(self, timeout: int = 30000):
        expect(self.q2_heading).to_be_visible(timeout=timeout)

    def select_regulated_by_mas_yes(self):
        self._click_safe(self.q2_yes_option)

    def continue_from_question_two(self):
        self._click_safe(self.q2_continue_button)
        self.page.wait_for_load_state("networkidle")

    def wait_for_question_three(self, timeout: int = 30000):
        expect(self.q3_heading).to_be_visible(timeout=timeout)

    def select_approached_institution_no(self):
        self._click_safe(self.q3_no_option)

    def continue_from_question_three(self):
        self._wait_overlay_to_clear(timeout=30000)
        try:
            expect(self.q3_continue_button).to_be_enabled(timeout=30000)
        except Exception:
            pass
        self._click_safe(self.q3_continue_button)
        self.page.wait_for_load_state("networkidle")
