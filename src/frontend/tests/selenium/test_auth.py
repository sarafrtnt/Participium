from __future__ import annotations

from uuid import uuid4

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from conftest import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    CITIZEN_EMAIL,
    CITIZEN_PASSWORD,
    OPERATOR_EMAIL,
    OPERATOR_PASSWORD,
    fill_input,
    wait_for_visible_id,
)


"""
Selenium acceptance tests for authentication, registration, and logout flows.

Covered official use cases:

- UC-01: Register account
  - Main scenario:
    Visitor fills the registration form, the system creates a pending account,
    exposes the verification link in the local development UI, the visitor opens
    the verification link, and the verified account can log in.
    Covered by: test_uc01_register_verify_and_login_success

  - Extension 4a: Username already taken.
    Covered by: test_uc01_duplicate_username_is_rejected

  - Extension 4b: Email already registered.
    Covered by: test_uc01_duplicate_email_is_rejected

  - Extension 4c: Required field missing.
    Covered by: test_uc01_register_missing_required_fields_uses_html_validation

  - Extension 5a: Verification link expired or not used in time.
    Not forced directly here because Selenium tests should not manipulate backend
    time, database rows, or token expiration state. The observable related
    behavior is covered by test_uc02_unverified_account_cannot_login: a pending,
    unverified account cannot authenticate.

- UC-02: Login
  - Main scenario:
    A registered and verified citizen logs in with valid credentials.
    Covered by: test_uc02_citizen_can_login_successfully

  - Extension 4a: Credentials are invalid.
    Covered by: test_uc02_invalid_credentials_show_login_error

  - Extension 4b: Account is not verified.
    Covered by: test_uc02_unverified_account_cannot_login

- UC-16: Logout
  - Main scenario:
    An authenticated user activates logout, the session is terminated, and
    restricted pages require authentication again.
    Covered for citizen by: test_uc16_citizen_can_logout_and_session_is_terminated
    Covered for all roles by:
    test_uc16_logout_terminates_session_for_all_authenticated_roles

  - Extension 2a: Session already expired.
    Covered by: test_uc16_session_already_expired_is_treated_as_logged_out
"""


def unique_registration_data():
    suffix = uuid4().hex[:10]
    return {
        "first_name": "Mario",
        "last_name": "Rossi",
        "username": f"selenium_user_{suffix}",
        "email": f"selenium_user_{suffix}@example.com",
        "password": "SecurePass123!",
    }


def submit_registration_form(driver, wait, data: dict[str, str]) -> None:
    wait.until(EC.presence_of_element_located((By.ID, "register-first-name")))

    fill_input(driver, "register-first-name", data["first_name"])
    fill_input(driver, "register-last-name", data["last_name"])
    fill_input(driver, "register-username", data["username"])
    fill_input(driver, "register-email", data["email"])
    fill_input(driver, "register-password", data["password"])

    driver.find_element(By.ID, "register-submit").click()


def register_pending_user(driver, base_url, wait, data: dict[str, str]) -> str:
    driver.get(f"{base_url}/register")

    submit_registration_form(driver, wait, data)

    success_message = wait_for_visible_id(wait, "register-success")
    verification_link = wait_for_visible_id(wait, "verification-link")

    assert success_message.is_displayed()
    assert verification_link.is_displayed()

    href = verification_link.get_attribute("href")

    assert href is not None
    assert href.strip() != ""

    return href


def login_with_credentials(
    driver,
    base_url,
    wait,
    identifier: str,
    password: str,
) -> None:
    driver.get(f"{base_url}/login")

    wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))

    fill_input(driver, "login-identifier", identifier)
    fill_input(driver, "login-password", password)

    driver.find_element(By.ID, "login-submit").click()


def logout(driver, wait, base_url) -> None:
    wait.until(EC.presence_of_element_located((By.ID, "logout-button")))

    driver.find_element(By.ID, "logout-button").click()

    wait.until(
        lambda current_driver: (
            "login" in current_driver.current_url
            or current_driver.current_url.rstrip("/") == base_url.rstrip("/")
            or len(current_driver.find_elements(By.ID, "nav-login")) > 0
            or len(current_driver.find_elements(By.ID, "logout-button")) == 0
        )
    )


def assert_restricted_page_requires_authentication(
    driver,
    base_url,
    wait,
    restricted_path: str,
    restricted_page_id: str,
) -> None:
    driver.get(f"{base_url}{restricted_path}")

    wait.until(
        lambda current_driver: (
            "login" in current_driver.current_url
            or current_driver.current_url.rstrip("/") == base_url.rstrip("/")
            or len(current_driver.find_elements(By.ID, "nav-login")) > 0
            or len(current_driver.find_elements(By.ID, restricted_page_id)) == 0
        )
    )

    assert driver.find_elements(By.ID, restricted_page_id) == []


class TestAuthentication:
    # UC-02 Main scenario:
    # verified citizen can log in with valid credentials.
    def test_uc02_citizen_can_login_successfully(
        self,
        driver,
        base_url,
        wait,
    ):
        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=CITIZEN_EMAIL,
            password=CITIZEN_PASSWORD,
        )

        wait.until(EC.url_contains("dashboard"))
        assert wait_for_visible_id(wait, "dashboard-page").is_displayed()

    # UC-02 Extension 4a:
    # invalid credentials are rejected and an error message is shown.
    def test_uc02_invalid_credentials_show_login_error(
        self,
        driver,
        base_url,
        wait,
    ):
        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier="wrong@example.com",
            password="WrongPass123!",
        )

        error_message = wait_for_visible_id(wait, "login-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""

    # UC-02 Extension 4b + UC-01 Extension 5a observable behavior:
    # a registered but not yet verified account cannot authenticate.
    def test_uc02_unverified_account_cannot_login(
        self,
        driver,
        base_url,
        wait,
    ):
        data = unique_registration_data()

        register_pending_user(driver, base_url, wait, data)

        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=data["email"],
            password=data["password"],
        )

        error_message = wait_for_visible_id(wait, "login-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""


class TestRegistration:
    # UC-01 Extension 4c:
    # missing required fields prevent registration through browser validation.
    def test_uc01_register_missing_required_fields_uses_html_validation(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/register")

        wait.until(EC.presence_of_element_located((By.ID, "register-first-name")))

        fill_input(driver, "register-first-name", "Mario")

        driver.find_element(By.ID, "register-submit").click()

        username_input = driver.find_element(By.ID, "register-username")
        username_valid = driver.execute_script(
            "return arguments[0].checkValidity();",
            username_input,
        )

        assert username_valid is False

    # UC-01 Main scenario:
    # successful registration, verification link opening, and login with verified account.
    def test_uc01_register_verify_and_login_success(
        self,
        driver,
        base_url,
        wait,
    ):
        data = unique_registration_data()

        verification_href = register_pending_user(driver, base_url, wait, data)

        driver.get(verification_href)

        wait.until(
            lambda current_driver: "login" in current_driver.current_url
            or "verify" in current_driver.current_url
            or len(current_driver.find_elements(By.ID, "login-identifier")) > 0
        )

        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=data["email"],
            password=data["password"],
        )

        wait.until(EC.url_contains("dashboard"))
        assert wait_for_visible_id(wait, "dashboard-page").is_displayed()

    # UC-01 Extension 4a:
    # registration with an already used username is rejected.
    def test_uc01_duplicate_username_is_rejected(
        self,
        driver,
        base_url,
        wait,
    ):
        data = unique_registration_data()

        register_pending_user(driver, base_url, wait, data)

        duplicate_username_data = unique_registration_data()
        duplicate_username_data["username"] = data["username"]

        driver.get(f"{base_url}/register")

        submit_registration_form(driver, wait, duplicate_username_data)

        error_message = wait_for_visible_id(wait, "register-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""

    # UC-01 Extension 4b:
    # registration with an already used email is rejected.
    def test_uc01_duplicate_email_is_rejected(
        self,
        driver,
        base_url,
        wait,
    ):
        data = unique_registration_data()

        register_pending_user(driver, base_url, wait, data)

        duplicate_email_data = unique_registration_data()
        duplicate_email_data["email"] = data["email"]

        driver.get(f"{base_url}/register")

        submit_registration_form(driver, wait, duplicate_email_data)

        error_message = wait_for_visible_id(wait, "register-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""


class TestLogout:
    # UC-16 Main scenario:
    # citizen can logout and then cannot access a citizen-only page.
    def test_uc16_citizen_can_logout_and_session_is_terminated(
        self,
        driver,
        base_url,
        wait,
    ):
        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=CITIZEN_EMAIL,
            password=CITIZEN_PASSWORD,
        )

        wait.until(EC.url_contains("dashboard"))
        assert wait_for_visible_id(wait, "dashboard-page").is_displayed()

        logout(driver, wait, base_url)

        wait.until(
            lambda current_driver: len(
                current_driver.find_elements(By.ID, "nav-login")
            )
            > 0
            or "login" in current_driver.current_url
            or current_driver.current_url.rstrip("/") == base_url.rstrip("/")
        )

        assert_restricted_page_requires_authentication(
            driver=driver,
            base_url=base_url,
            wait=wait,
            restricted_path="/reports/new",
            restricted_page_id="new-report-page",
        )

    # UC-16 Main scenario / FR-19:
    # logout terminates the authenticated session for Citizen, Operator, and Admin.
    @pytest.mark.parametrize(
        (
            "identifier",
            "password",
            "expected_url_part",
            "restricted_path",
            "restricted_page_id",
        ),
        [
            (
                CITIZEN_EMAIL,
                CITIZEN_PASSWORD,
                "dashboard",
                "/reports/new",
                "new-report-page",
            ),
            (
                OPERATOR_EMAIL,
                OPERATOR_PASSWORD,
                "operator",
                "/operator",
                "operator-page",
            ),
            (
                ADMIN_EMAIL,
                ADMIN_PASSWORD,
                "admin",
                "/admin",
                "admin-page",
            ),
        ],
    )
    def test_uc16_logout_terminates_session_for_all_authenticated_roles(
        self,
        driver,
        base_url,
        wait,
        identifier,
        password,
        expected_url_part,
        restricted_path,
        restricted_page_id,
    ):
        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=identifier,
            password=password,
        )

        wait.until(EC.url_contains(expected_url_part))

        logout(driver, wait, base_url)

        wait.until(
            lambda current_driver: len(
                current_driver.find_elements(By.ID, "nav-login")
            )
            > 0
            or "login" in current_driver.current_url
            or current_driver.current_url.rstrip("/") == base_url.rstrip("/")
        )

        assert_restricted_page_requires_authentication(
            driver=driver,
            base_url=base_url,
            wait=wait,
            restricted_path=restricted_path,
            restricted_page_id=restricted_page_id,
        )

    # UC-16 Extension 2a:
    # an expired/cleared session is treated as logged out.
    def test_uc16_session_already_expired_is_treated_as_logged_out(
        self,
        driver,
        base_url,
        wait,
    ):
        login_with_credentials(
            driver=driver,
            base_url=base_url,
            wait=wait,
            identifier=CITIZEN_EMAIL,
            password=CITIZEN_PASSWORD,
        )

        wait.until(EC.url_contains("dashboard"))
        assert wait_for_visible_id(wait, "dashboard-page").is_displayed()

        driver.execute_script("window.localStorage.clear();")
        driver.execute_script("window.sessionStorage.clear();")
        driver.delete_all_cookies()

        assert_restricted_page_requires_authentication(
            driver=driver,
            base_url=base_url,
            wait=wait,
            restricted_path="/reports/new",
            restricted_page_id="new-report-page",
        )