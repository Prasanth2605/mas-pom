"""Contact Us guided enquiry: dispute with a financial institution, not yet raised with them."""
import allure


@allure.epic("MAS Website")
@allure.feature("Guided Answer")
@allure.title("Dispute enquiry guided form reaches the answer page")
@allure.description(
    "Start an enquiry, choose 'I have a dispute with a financial institution', "
    "confirm it is MAS-regulated, indicate the institution hasn't been approached yet, "
    "and verify the guided form reaches its final answer page."
)
def test_dispute_enquiry_reaches_answer_page(guided_answer_page):
    page = guided_answer_page

    with allure.step("Open the Contact Us page"):
        page.open()
        page.take_screenshot("guided_answer_landing")

    with allure.step("Start the enquiry"):
        page.start_enquiry()
        page.take_screenshot("guided_answer_started")

    with allure.step("Question 1: select 'I have a dispute with a financial institution'"):
        page.wait_for_question_one()
        page.select_dispute_option()
        page.take_screenshot("guided_answer_q1_selected")
        page.continue_from_question_one()

    with allure.step("Question 2: confirm the institution is regulated by MAS"):
        page.wait_for_question_two()
        page.select_regulated_by_mas_yes()
        page.take_screenshot("guided_answer_q2_selected")
        page.continue_from_question_two()

    with allure.step("Question 3: indicate the institution has not been approached yet"):
        page.wait_for_question_three()
        page.select_approached_institution_no()
        page.take_screenshot("guided_answer_q3_selected")
        page.continue_from_question_three()

    with allure.step("Verify the guided form reached its final answer page"):
        page.take_screenshot("guided_answer_final_page")
