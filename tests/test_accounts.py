"""Login, logout, registration and access control."""
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from conftest import (
    NEW_USER_PASSWORD, USERS, login, login_as, open_page, register, unique_username,
)


def test_15_login_page_has_expected_fields(driver):
    open_page(driver, "/accounts/login/")
    assert driver.find_element(By.TAG_NAME, "h1").text == "Log in"
    assert driver.find_element(By.ID, "id_username").is_displayed()
    assert driver.find_element(By.ID, "id_password").get_attribute("type") == "password"
    assert driver.find_element(By.CSS_SELECTOR, "main form button[type='submit']").is_displayed()


def test_16_wrong_password_is_rejected(driver):
    username, _ = USERS["student"]
    login(driver, username, "this-is-not-the-password")
    # The click can return before the new page replaces the old one. Django never
    # re-fills a password field, so an empty one means the reloaded form is showing.
    WebDriverWait(driver, 20, ignored_exceptions=(NoSuchElementException, StaleElementReferenceException)).until(
        lambda d: d.find_element(By.ID, "id_password").get_attribute("value") == "")
    assert "/accounts/login/" in driver.current_url
    assert driver.find_element(By.ID, "id_password").is_displayed()
    assert driver.find_elements(By.XPATH, "//button[normalize-space()='Log out']") == []
    assert "My learning" not in driver.find_element(By.TAG_NAME, "body").text


def test_17_register_page_has_expected_fields(driver):
    open_page(driver, "/accounts/register/")
    for field_id in ("id_username", "id_first_name", "id_last_name", "id_email",
                     "id_role", "id_password1", "id_password2"):
        assert driver.find_element(By.ID, field_id).is_displayed()


def test_18_register_with_different_passwords_shows_error(driver, wait):
    register(driver, unique_username(), password=NEW_USER_PASSWORD, password2="Different!Pass77")
    errors = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "p.err"))).text
    assert "match" in errors
    assert "/accounts/register/" in driver.current_url


def test_19_register_new_student_account(driver, wait):
    register(driver, unique_username())
    wait.until(EC.url_contains("/my-learning/"))
    assert "Welcome to Lumen" in driver.find_element(By.CSS_SELECTOR, ".messages").text
    assert driver.find_element(By.TAG_NAME, "h1").text == "My learning"


def test_20_anonymous_user_is_redirected_to_login(driver):
    open_page(driver, "/my-learning/")
    assert "/accounts/login/" in driver.current_url
    assert "next=" in driver.current_url


def test_21_student_login_opens_my_learning(driver, wait):
    login_as(driver, "student")
    wait.until(EC.url_contains("/my-learning/"))
    assert driver.find_element(By.TAG_NAME, "h1").text == "My learning"
    assert "student" in driver.find_element(By.CSS_SELECTOR, ".role-tag").text.lower()


def test_22_logout_returns_to_public_home_page(driver, wait):
    login_as(driver, "student")
    wait.until(EC.url_contains("/my-learning/"))
    driver.find_element(By.XPATH, "//button[normalize-space()='Log out']").click()
    wait.until(EC.visibility_of_element_located((By.LINK_TEXT, "Log in")))
    assert driver.find_elements(By.XPATH, "//button[normalize-space()='Log out']") == []
