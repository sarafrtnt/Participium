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
    click_by_id,
    fill_input,
    wait_for_visible_id,
)


"""
Selenium acceptance tests for Administrator flows.

Covered official use cases:

- UC-13: View private statistics
  - Main scenario:
    Administrator navigates to the private statistics/admin dashboard and sees
    private analytics/metrics.
    Covered by: test_uc13_admin_can_view_private_statistics

  - Minimum guarantee:
    Users without administrator privileges cannot access private statistics.
    Covered by:
      - test_uc13_citizen_cannot_access_admin_dashboard
      - test_uc13_operator_cannot_access_admin_dashboard

  - Extension 2a:
    No data for a breakdown.
    Not forced directly because the current admin UI exposes aggregated private
    metrics, but the Selenium test suite does not control the database dataset
    to create an empty private-statistics breakdown in a stable way.

- UC-14: Manage categories and configuration
  - Main scenario:
    Administrator views current configuration, including categories and user
    management options, performs a valid configuration change, and receives
    confirmation.
    Covered by:
      - test_uc14_admin_can_create_category
      - test_uc14_admin_can_view_user_management_fields
      - test_uc14_admin_can_edit_user_and_restore_original_value

  - Extension 4a:
    Administrator attempts to delete a category still used by reports.
    Not forced directly because the current admin UI does not expose a category
    delete button/action. Since Selenium tests only browser-observable behavior,
    this extension cannot be exercised without inventing a non-UI operation.

  - Extension 4b:
    Category name already exists.
    Covered by: test_uc14_duplicate_category_name_shows_error
"""


ADMIN_CATEGORY_ROW_XPATH = "//*[starts-with(@id, 'admin-category-row-')]"
ADMIN_USER_ROW_XPATH = "//*[starts-with(@id, 'admin-user-row-')]"
ADMIN_METRIC_ITEM_XPATH = "//*[starts-with(@id, 'admin-metric-item-')]"


def login_with_credentials(
    driver,
    base_url,
    wait,
    identifier: str,
    password: str,
    expected_url_part: str,
) -> None:
    driver.get(f"{base_url}/login")

    wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))

    fill_input(driver, "login-identifier", identifier)
    fill_input(driver, "login-password", password)

    click_by_id(driver, wait, "login-submit")

    wait.until(EC.url_contains(expected_url_part))


def login_as_admin(driver, base_url, wait) -> None:
    login_with_credentials(
        driver=driver,
        base_url=base_url,
        wait=wait,
        identifier=ADMIN_EMAIL,
        password=ADMIN_PASSWORD,
        expected_url_part="/admin",
    )

    wait_for_visible_id(wait, "admin-page")


def login_as_citizen(driver, base_url, wait) -> None:
    login_with_credentials(
        driver=driver,
        base_url=base_url,
        wait=wait,
        identifier=CITIZEN_EMAIL,
        password=CITIZEN_PASSWORD,
        expected_url_part="dashboard",
    )


def login_as_operator(driver, base_url, wait) -> None:
    login_with_credentials(
        driver=driver,
        base_url=base_url,
        wait=wait,
        identifier=OPERATOR_EMAIL,
        password=OPERATOR_PASSWORD,
        expected_url_part="/operator",
    )

    wait_for_visible_id(wait, "operator-page")


def admin_category_rows(driver):
    return driver.find_elements(By.XPATH, ADMIN_CATEGORY_ROW_XPATH)


def admin_user_rows(driver):
    return driver.find_elements(By.XPATH, ADMIN_USER_ROW_XPATH)


def admin_metric_items(driver):
    return driver.find_elements(By.XPATH, ADMIN_METRIC_ITEM_XPATH)


def wait_for_admin_dashboard(wait) -> None:
    wait_for_visible_id(wait, "admin-page")


def wait_for_admin_category_rows(wait):
    return wait.until(
        lambda driver: admin_category_rows(driver),
        message="Expected at least one category row in the admin dashboard.",
    )


def wait_for_admin_user_rows(wait):
    return wait.until(
        lambda driver: admin_user_rows(driver),
        message="Expected at least one user row in the admin dashboard.",
    )


def wait_for_admin_metrics(wait):
    return wait.until(
        lambda driver: admin_metric_items(driver),
        message="Expected at least one private metric item in the admin dashboard.",
    )


def get_id_suffix(element, prefix: str) -> str:
    element_id = element.get_attribute("id") or ""

    assert element_id.startswith(prefix)

    return element_id.replace(prefix, "", 1)


def get_input_value(driver, element_id: str) -> str:
    return driver.find_element(By.ID, element_id).get_attribute("value") or ""


def set_input_value(driver, wait, element_id: str, value: str) -> None:
    fill_input(driver, element_id, value)

    wait.until(
        lambda current_driver: get_input_value(current_driver, element_id) == value,
        message=f"Expected {element_id} value to become {value!r}.",
    )


def visible_error_text(driver) -> str:
    errors = driver.find_elements(By.ID, "admin-error")

    for error in errors:
        if error.is_displayed():
            return error.text.strip()

    return ""


def category_name_exists(driver, category_name: str) -> bool:
    for row in admin_category_rows(driver):
        row_id = get_id_suffix(row, "admin-category-row-")
        name_fields = driver.find_elements(By.ID, f"admin-category-name-{row_id}")

        if name_fields and name_fields[0].get_attribute("value") == category_name:
            return True

    return False


class TestAdminPrivateStatistics:
    # UC-13 Main scenario:
    # administrator can view private analytics/metrics.
    def test_uc13_admin_can_view_private_statistics(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_admin(driver, base_url, wait)
        wait_for_admin_dashboard(wait)

        metrics = wait_for_admin_metrics(wait)

        assert len(metrics) > 0

        for metric in metrics:
            assert metric.is_displayed()
            assert metric.text.strip() != ""

    # UC-13 Minimum guarantee:
    # citizen cannot access administrator-only private statistics/dashboard.
    def test_uc13_citizen_cannot_access_admin_dashboard(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_citizen(driver, base_url, wait)

        driver.get(f"{base_url}/admin")

        wait.until(
            lambda current_driver: (
                "/admin" not in current_driver.current_url
                or len(current_driver.find_elements(By.ID, "admin-page")) == 0
            ),
            message="Expected citizen not to access admin dashboard.",
        )

        assert driver.find_elements(By.ID, "admin-page") == []

    # UC-13 Minimum guarantee:
    # operator cannot access administrator-only private statistics/dashboard.
    def test_uc13_operator_cannot_access_admin_dashboard(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)

        driver.get(f"{base_url}/admin")

        wait.until(
            lambda current_driver: (
                "/admin" not in current_driver.current_url
                or len(current_driver.find_elements(By.ID, "admin-page")) == 0
            ),
            message="Expected operator not to access admin dashboard.",
        )

        assert driver.find_elements(By.ID, "admin-page") == []


class TestAdminSystemConfiguration:
    # UC-14 Main scenario / documented BUG-UC14-02:
    # creating a valid category can intermittently fail to update the admin table.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC14-02: after submitting a valid new category, the admin dashboard "
            "can intermittently fail to show the newly created category in the table."
        )
    )
    def test_uc14_admin_can_create_category(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_admin(driver, base_url, wait)
        wait_for_admin_dashboard(wait)
        wait_for_admin_category_rows(wait)

        category_name = f"Selenium Category {uuid4().hex[:8]}"

        set_input_value(driver, wait, "admin-new-category-name", category_name)

        click_by_id(driver, wait, "admin-new-category-submit")

        wait.until(
            lambda current_driver: category_name_exists(
                current_driver,
                category_name,
            ),
            message="Expected the newly created category to appear in the category table.",
        )

        assert visible_error_text(driver) == ""

    # UC-14 Extension 4b:
    # duplicate category name is rejected with an admin error.
    def test_uc14_duplicate_category_name_shows_error(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_admin(driver, base_url, wait)
        wait_for_admin_dashboard(wait)

        rows = wait_for_admin_category_rows(wait)
        first_row_id = get_id_suffix(rows[0], "admin-category-row-")

        existing_name = get_input_value(
            driver,
            f"admin-category-name-{first_row_id}",
        )

        assert existing_name.strip() != ""

        set_input_value(driver, wait, "admin-new-category-name", existing_name)

        click_by_id(driver, wait, "admin-new-category-submit")

        error = wait_for_visible_id(wait, "admin-error")

        assert error.is_displayed()
        assert error.text.strip() != ""

    # UC-14 Main scenario:
    # administrator can view current user management configuration fields.
    def test_uc14_admin_can_view_user_management_fields(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_admin(driver, base_url, wait)
        wait_for_admin_dashboard(wait)

        rows = wait_for_admin_user_rows(wait)
        first_row_id = get_id_suffix(rows[0], "admin-user-row-")

        assert wait_for_visible_id(
            wait,
            f"admin-user-first-name-{first_row_id}",
        ).is_displayed()
        assert wait_for_visible_id(
            wait,
            f"admin-user-last-name-{first_row_id}",
        ).is_displayed()
        assert wait_for_visible_id(
            wait,
            f"admin-user-email-{first_row_id}",
        ).is_displayed()
        assert wait_for_visible_id(
            wait,
            f"admin-user-save-{first_row_id}",
        ).is_displayed()

    # UC-14 Main scenario / documented BUG-UC14-01:
    # admin user editing can intermittently fail while editing or reloading admin data.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC14-01: admin user editing can intermittently fail. The UI may "
            "not apply the typed value to the user field, or after saving it may "
            "show 'Unable to load admin data.'"
        )
    )
    def test_uc14_admin_can_edit_user_and_restore_original_value(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_admin(driver, base_url, wait)
        wait_for_admin_dashboard(wait)

        rows = wait_for_admin_user_rows(wait)
        first_row_id = get_id_suffix(rows[0], "admin-user-row-")

        field_id = f"admin-user-last-name-{first_row_id}"
        save_button_id = f"admin-user-save-{first_row_id}"

        original_value = get_input_value(driver, field_id)
        temporary_value = f"Selenium{uuid4().hex[:8]}"

        try:
            set_input_value(driver, wait, field_id, temporary_value)

            click_by_id(driver, wait, save_button_id)

            success = wait_for_visible_id(wait, "admin-success")

            assert success.is_displayed()
            assert get_input_value(driver, field_id) == temporary_value
            assert visible_error_text(driver) == ""

        finally:
            set_input_value(driver, wait, field_id, original_value)

            click_by_id(driver, wait, save_button_id)

            wait_for_visible_id(wait, "admin-success")