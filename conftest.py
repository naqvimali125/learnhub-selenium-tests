import os
import uuid

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get("BASE_URL", "http://localhost:8081").rstrip("/")

USERS = {
    "student": (os.environ.get("STUDENT_USER", "sara"), os.environ.get("STUDENT_PASS", "learn123")),
    "instructor": (os.environ.get("INSTRUCTOR_USER", "maya"), os.environ.get("INSTRUCTOR_PASS", "teach123")),
    "admin": (os.environ.get("ADMIN_USER", "admin"), os.environ.get("ADMIN_PASS", "Admin@12345")),
}

NEW_USER_PASSWORD = "Sel3nium!Pass99"


def make_driver():
    """Headless Chrome, as required for the Jenkins pipeline on EC2."""
    options = Options()
    options.binary_location = os.environ.get("CHROME_BIN", "/usr/bin/google-chrome")
    for arg in (
        "--headless=new",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--window-size=1366,900",
        "--lang=en-US",
    ):
        options.add_argument(arg)
    service = Service(os.environ.get("CHROMEDRIVER", "/usr/local/bin/chromedriver"))
    return webdriver.Chrome(service=service, options=options)


@pytest.fixture
def driver():
    browser = make_driver()
    yield browser
    browser.quit()


@pytest.fixture
def wait(driver):
    return WebDriverWait(driver, 20)


def open_page(driver, path):
    driver.get(BASE_URL + path)


def login(driver, username, password):
    open_page(driver, "/accounts/login/")
    driver.find_element(By.ID, "id_username").send_keys(username)
    driver.find_element(By.ID, "id_password").send_keys(password)
    driver.find_element(By.CSS_SELECTOR, "main form button[type='submit']").click()


def login_as(driver, role):
    username, password = USERS[role]
    login(driver, username, password)


def unique_username():
    return "selenium_" + uuid.uuid4().hex[:8]


def register(driver, username, role="student", password=NEW_USER_PASSWORD, password2=None):
    open_page(driver, "/accounts/register/")
    driver.find_element(By.ID, "id_username").send_keys(username)
    driver.find_element(By.ID, "id_first_name").send_keys("Selenium")
    driver.find_element(By.ID, "id_last_name").send_keys("Tester")
    driver.find_element(By.ID, "id_email").send_keys(username + "@example.com")
    driver.find_element(By.ID, "id_password1").send_keys(password)
    driver.find_element(By.ID, "id_password2").send_keys(password if password2 is None else password2)
    driver.find_element(By.CSS_SELECTOR, "main form button[type='submit']").click()


def course_card(title):
    return "//a[contains(@class,'course-card')][.//h3[normalize-space()='%s']]" % title
