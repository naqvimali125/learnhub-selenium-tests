"""Pages that anyone can open without logging in."""
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import course_card, open_page


def test_01_home_page_title(driver):
    open_page(driver, "/")
    assert "Lumen Learning" in driver.title


def test_02_home_page_hero_heading(driver):
    open_page(driver, "/")
    heading = driver.find_element(By.TAG_NAME, "h1").text
    assert heading.startswith("Pick a course.")
    assert heading.endswith("Get the certificate.")


def test_03_home_page_lists_featured_courses(driver):
    open_page(driver, "/")
    cards = driver.find_elements(By.CSS_SELECTOR, "a.course-card")
    assert len(cards) >= 3


def test_04_home_page_shows_platform_figures(driver):
    open_page(driver, "/")
    figures = driver.find_elements(By.CSS_SELECTOR, ".figure b")
    assert len(figures) == 3
    assert all(f.text.strip().isdigit() for f in figures)


def test_05_home_search_opens_course_list(driver, wait):
    open_page(driver, "/")
    box = driver.find_element(By.CSS_SELECTOR, "form.search input[name='q']")
    box.send_keys("Python")
    box.send_keys(Keys.ENTER)
    wait.until(EC.url_contains("/courses/"))
    assert "q=Python" in driver.current_url
    assert driver.find_elements(By.XPATH, course_card("Python for Beginners"))


def test_06_courses_link_in_navigation(driver, wait):
    open_page(driver, "/")
    driver.find_element(By.XPATH, "//nav[@aria-label='Main']//a[normalize-space()='Courses']").click()
    wait.until(EC.url_contains("/courses/"))
    assert driver.find_element(By.TAG_NAME, "h1").text == "Courses"


def test_07_course_list_shows_seeded_courses(driver):
    open_page(driver, "/courses/")
    titles = [h.text for h in driver.find_elements(By.CSS_SELECTOR, "a.course-card h3")]
    for expected in ("Python for Beginners", "Database Design with SQL", "Cloud Basics on AWS"):
        assert expected in titles


def test_08_course_search_returns_matching_course(driver):
    open_page(driver, "/courses/?q=Python")
    titles = [h.text for h in driver.find_elements(By.CSS_SELECTOR, "a.course-card h3")]
    assert "Python for Beginners" in titles
    assert "Cloud Basics on AWS" not in titles


def test_09_course_search_without_match_shows_message(driver):
    open_page(driver, "/courses/?q=zzzznotacourse")
    assert driver.find_elements(By.CSS_SELECTOR, "a.course-card") == []
    assert "No courses match those filters." in driver.find_element(By.CSS_SELECTOR, ".empty").text


def test_10_course_level_filter(driver, wait):
    open_page(driver, "/courses/")
    Select(driver.find_element(By.CSS_SELECTOR, "form.filters select[name='level']")).select_by_value("beginner")
    driver.find_element(By.CSS_SELECTOR, "form.filters button[type='submit']").click()
    wait.until(EC.url_contains("level=beginner"))
    cards = driver.find_elements(By.CSS_SELECTOR, "a.course-card")
    assert len(cards) >= 1
    assert all("Beginner" in card.text for card in cards)


def test_11_course_detail_page_content(driver, wait):
    open_page(driver, "/courses/")
    driver.find_element(By.XPATH, course_card("Python for Beginners")).click()
    wait.until(EC.url_matches(r"/courses/[a-z0-9-]+/$"))
    assert driver.find_element(By.TAG_NAME, "h1").text == "Python for Beginners"
    page = driver.find_element(By.TAG_NAME, "body").text
    assert "Setting up and running Python" in page
    assert "Maya Rahman" in page


def test_12_anonymous_visitor_is_asked_to_log_in_to_enroll(driver, wait):
    open_page(driver, "/courses/")
    driver.find_element(By.XPATH, course_card("Cloud Basics on AWS")).click()
    wait.until(EC.url_matches(r"/courses/[a-z0-9-]+/$"))
    assert driver.find_element(By.LINK_TEXT, "Log in to enroll").is_displayed()
    assert driver.find_elements(By.XPATH, "//button[normalize-space()='Enroll now']") == []


def test_13_unknown_page_shows_not_found_message(driver):
    open_page(driver, "/this-page-does-not-exist/")
    assert "We could not find that page" in driver.find_element(By.TAG_NAME, "h1").text


def test_14_health_endpoint_reports_ok(driver):
    open_page(driver, "/health/")
    assert driver.find_element(By.TAG_NAME, "body").text.strip() == "ok"
