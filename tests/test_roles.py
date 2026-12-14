"""What each role sees after logging in, and the enrolment flow."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import course_card, login_as, open_page, register, unique_username


def test_23_student_dashboard_lists_enrolled_course(driver, wait):
    login_as(driver, "student")
    wait.until(EC.url_contains("/my-learning/"))
    assert "Python for Beginners" in driver.find_element(By.TAG_NAME, "main").text


def test_24_instructor_login_opens_teaching_dashboard(driver, wait):
    login_as(driver, "instructor")
    wait.until(EC.url_contains("/teach/"))
    assert driver.find_element(By.TAG_NAME, "h1").text == "Teaching"
    assert "Python for Beginners" in driver.find_element(By.TAG_NAME, "table").text


def test_25_admin_login_opens_admin_panel(driver, wait):
    login_as(driver, "admin")
    wait.until(EC.url_contains("/panel/"))
    assert driver.find_element(By.TAG_NAME, "h1").text == "Admin panel"


def test_26_student_cannot_open_teaching_area(driver, wait):
    login_as(driver, "student")
    wait.until(EC.url_contains("/my-learning/"))
    open_page(driver, "/teach/")
    assert "You do not have access to this page" in driver.find_element(By.TAG_NAME, "h1").text


def test_27_new_student_can_enroll_in_a_course(driver, wait):
    register(driver, unique_username())
    wait.until(EC.url_contains("/my-learning/"))
    open_page(driver, "/courses/")
    driver.find_element(By.XPATH, course_card("Cloud Basics on AWS")).click()
    wait.until(EC.element_to_be_clickable((By.XPATH, "//button[normalize-space()='Enroll now']"))).click()
    wait.until(EC.url_contains("/lessons/"))
    assert "You are enrolled in Cloud Basics on AWS" in driver.find_element(By.CSS_SELECTOR, ".messages").text
