from __future__ import annotations

import shutil

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


CITIZEN_EMAIL = "citizen@example.com"
CITIZEN_PASSWORD = "Citizen123!"

OPERATOR_EMAIL = "operator@example.com"
OPERATOR_PASSWORD = "Operator123!"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "Admin123!"


@pytest.fixture(scope="session")
def base_url():
    return "http://localhost:5173"


@pytest.fixture(scope="session")
def download_dir(tmp_path_factory):
    path = tmp_path_factory.mktemp("selenium_downloads")
    yield path
    shutil.rmtree(path, ignore_errors=True)


@pytest.fixture(scope="function")
def driver(download_dir):
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-search-engine-choice-screen")
    chrome_options.add_argument("--log-level=3")
    chrome_options.add_argument("--disable-features=PasswordLeakDetection,PasswordManagerOnboarding")

    prefs = {
        "download.default_directory": str(download_dir),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "safebrowsing.enabled": True,

        # Disable Chrome password manager / breach warning popups during Selenium tests.
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    }
    chrome_options.add_experimental_option("prefs", prefs)

    browser = webdriver.Chrome(options=chrome_options)

    yield browser

    browser.quit()

@pytest.fixture(scope="function")
def wait(driver):
    return WebDriverWait(driver, 15)


def fill_input(driver, element_id: str, value: str) -> None:
    field = driver.find_element(By.ID, element_id)
    field.send_keys(Keys.CONTROL + "a")
    field.send_keys(Keys.DELETE)
    field.send_keys(value)


def login(driver, base_url, wait, identifier: str, password: str, expected_url_part: str) -> None:
    driver.get(f"{base_url}/login")

    wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))

    fill_input(driver, "login-identifier", identifier)
    fill_input(driver, "login-password", password)

    driver.find_element(By.ID, "login-submit").click()

    wait.until(EC.url_contains(expected_url_part))


@pytest.fixture
def login_as_citizen(driver, base_url, wait):
    def _login():
        login(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=CITIZEN_EMAIL,
            password=CITIZEN_PASSWORD,
            expected_url_part="dashboard",
        )

    return _login


@pytest.fixture
def login_as_operator(driver, base_url, wait):
    def _login():
        login(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=OPERATOR_EMAIL,
            password=OPERATOR_PASSWORD,
            expected_url_part="operator",
        )

    return _login


@pytest.fixture
def login_as_admin(driver, base_url, wait):
    def _login():
        login(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=ADMIN_EMAIL,
            password=ADMIN_PASSWORD,
            expected_url_part="admin",
        )

    return _login


def wait_for_visible_id(wait, element_id: str):
    return wait.until(EC.visibility_of_element_located((By.ID, element_id)))


def wait_for_clickable_id(wait, element_id: str):
    return wait.until(EC.element_to_be_clickable((By.ID, element_id)))


def click_by_id(driver, wait, element_id: str) -> None:
    element = wait_for_clickable_id(wait, element_id)
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
    driver.execute_script("arguments[0].click();", element)


def first_element_by_id_prefix(wait, prefix: str):
    return wait.until(
        EC.presence_of_element_located(
            (By.XPATH, f"//*[starts-with(@id, '{prefix}')]")
        )
    )


def elements_by_id_prefix(driver, prefix: str):
    return driver.find_elements(By.XPATH, f"//*[starts-with(@id, '{prefix}')]")


def first_link_containing_id(wait, fragment: str):
    return wait.until(
        EC.element_to_be_clickable(
            (By.XPATH, f"(//a[contains(@id, '{fragment}')])[1]")
        )
    )