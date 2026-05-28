from __future__ import annotations

from uuid import uuid4

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import (
    click_by_id,
    fill_input,
    wait_for_visible_id,
)


"""
Selenium acceptance tests for Municipal Operator flows.

Covered official use cases:

- UC-10: Manage report
  - Main scenario:
    Municipal Operator opens the operator dashboard, works on an already
    assigned report, changes its status with a note, and the report remains
    manageable from the assigned reports table.
    Covered by: test_uc10_operator_can_update_assigned_report_status

  - Extension 5a:
    Rejected status selected without motivation.
    Covered by: test_uc10_rejection_without_motivation_shows_error

  - BUG-UC10-UC11-01:
    Assigning a pending report can intermittently fail with 401 Unauthorized,
    even though the UI shows an authenticated operator session.
    Covered by: test_uc10_assign_pending_report_should_move_to_assigned_reports
    Marked as implementation_bug.

  - Extension 6a:
    Email service unavailable is not forced from Selenium, because that would
    require manipulating backend/email gateway behavior. The observable UI
    status update path is covered by the main scenario.

- UC-11: Send message to Citizen
  - Main scenario:
    Municipal Operator opens an active assigned report detail, sends a non-empty
    message, and the message appears in the conversation.
    Covered by: test_uc11_operator_can_send_message_to_citizen

  - Extension 3a:
    Empty message body is rejected by browser validation.
    Covered by: test_uc11_empty_message_is_rejected

  - Extension 4a:
    Email service unavailable is not forced from Selenium, because in-platform
    message delivery is the browser-observable behavior and email failure needs
    backend/email gateway manipulation.
"""


OPERATOR_EMAIL = "operator@example.com"
OPERATOR_PASSWORD = "Operator123!"

PENDING_ROW_XPATH = "//tr[starts-with(@id, 'pending-report-row-')]"
ASSIGNED_ROW_XPATH = "//tr[starts-with(@id, 'assigned-report-row')]"
MESSAGE_ITEM_XPATH = "//*[starts-with(@id, 'message-item-')]"

TERMINAL_STATUSES = {"Resolved", "Rejected"}

VALID_TRANSITIONS = {
    "Assigned": ["In Progress", "Suspended", "Resolved"],
    "In Progress": ["Suspended", "Resolved"],
    "Suspended": ["In Progress", "Resolved"],
}


def login_as_operator(driver, base_url, wait) -> None:
    driver.get(f"{base_url}/login")

    wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))

    fill_input(driver, "login-identifier", OPERATOR_EMAIL)
    fill_input(driver, "login-password", OPERATOR_PASSWORD)

    click_by_id(driver, wait, "login-submit")

    wait.until(EC.url_contains("/operator"))
    wait_for_visible_id(wait, "operator-page")


def pending_report_rows(driver):
    return driver.find_elements(By.XPATH, PENDING_ROW_XPATH)


def assigned_report_rows(driver):
    return driver.find_elements(By.XPATH, ASSIGNED_ROW_XPATH)


def wait_for_operator_page(wait) -> None:
    wait_for_visible_id(wait, "operator-page")
    wait_for_visible_id(wait, "operator-summary-section")
    wait_for_visible_id(wait, "assigned-reports-section")
    wait_for_visible_id(wait, "assigned-reports-table")
    wait_for_visible_id(wait, "assigned-reports-table-body")


def wait_for_assigned_rows(wait):
    return wait.until(
        lambda driver: assigned_report_rows(driver),
        message="Expected at least one assigned report in the operator dashboard.",
    )


def assigned_report_row_ids(driver) -> list[str]:
    return [
        row.get_attribute("id")
        for row in assigned_report_rows(driver)
        if row.get_attribute("id")
    ]


def pending_report_row_ids(driver) -> list[str]:
    return [
        row.get_attribute("id")
        for row in pending_report_rows(driver)
        if row.get_attribute("id")
    ]


def get_report_id_from_row_id(row_id: str, prefix: str) -> str:
    assert row_id.startswith(prefix)

    return row_id.replace(prefix, "", 1)


def get_visible_error_text(driver, element_id: str) -> str:
    errors = driver.find_elements(By.ID, element_id)

    for error in errors:
        if error.is_displayed():
            return error.text.strip()

    return ""


def get_assigned_report_status(driver, report_id: str) -> str:
    status_select = driver.find_element(By.ID, f"assigned-report-status-{report_id}")

    return Select(status_select).first_selected_option.get_attribute("value") or ""


def assigned_report_has_transition(driver, report_id: str) -> bool:
    current_status = get_assigned_report_status(driver, report_id)
    available_values = [
        option.get_attribute("value")
        for option in Select(
            driver.find_element(By.ID, f"assigned-report-status-{report_id}")
        ).options
    ]

    for candidate in VALID_TRANSITIONS.get(current_status, []):
        if candidate in available_values:
            return True

    return False


def get_first_assigned_report_id(driver, wait) -> str:
    wait_for_assigned_rows(wait)

    row_ids = assigned_report_row_ids(driver)

    assert row_ids, "Expected at least one assigned report."

    return get_report_id_from_row_id(row_ids[0], "assigned-report-row-")


def get_first_updatable_assigned_report_id(driver, wait) -> str:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        report_id = get_report_id_from_row_id(row_id, "assigned-report-row-")

        if assigned_report_has_transition(driver, report_id):
            return report_id

    pytest.skip(
        "No assigned report with a safe status transition is available in the current seed data."
    )


def get_first_messageable_assigned_report_id(driver, wait) -> str:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        report_id = get_report_id_from_row_id(row_id, "assigned-report-row-")
        status = get_assigned_report_status(driver, report_id)

        if status not in TERMINAL_STATUSES:
            return report_id

    pytest.skip(
        "No active assigned report available for UC-11 messaging in the current seed data."
    )


def select_status(status_select, status_value: str) -> None:
    Select(status_select).select_by_value(status_value)


def choose_next_status(driver, report_id: str) -> str:
    current_status = get_assigned_report_status(driver, report_id)
    available_values = [
        option.get_attribute("value")
        for option in Select(
            driver.find_element(By.ID, f"assigned-report-status-{report_id}")
        ).options
    ]

    for candidate in VALID_TRANSITIONS.get(current_status, []):
        if candidate in available_values:
            return candidate

    pytest.skip(
        f"No safe status transition available from current status {current_status!r}."
    )


def open_first_assigned_report_detail(driver, wait) -> str:
    report_id = get_first_assigned_report_id(driver, wait)

    expected_title = driver.find_element(
        By.ID,
        f"assigned-report-row-{report_id}-title",
    ).text.strip()

    click_by_id(driver, wait, f"assigned-report-row-{report_id}-open-detail")

    wait.until(EC.url_contains(f"/reports/{report_id}"))
    wait_for_visible_id(wait, "report-detail-page")

    assert wait_for_visible_id(wait, "report-detail-title").text.strip() == expected_title

    return report_id


def open_first_messageable_assigned_report_detail(driver, wait) -> str:
    report_id = get_first_messageable_assigned_report_id(driver, wait)

    expected_title = driver.find_element(
        By.ID,
        f"assigned-report-row-{report_id}-title",
    ).text.strip()

    click_by_id(driver, wait, f"assigned-report-row-{report_id}-open-detail")

    wait.until(EC.url_contains(f"/reports/{report_id}"))
    wait_for_visible_id(wait, "report-detail-page")

    assert wait_for_visible_id(wait, "report-detail-title").text.strip() == expected_title

    return report_id


class TestOperatorReportManagement:
    # UC-10 Main scenario:
    # operator updates the status of an already assigned report with a note.
    def test_uc10_operator_can_update_assigned_report_status(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)
        wait_for_operator_page(wait)

        report_id = get_first_updatable_assigned_report_id(driver, wait)
        next_status = choose_next_status(driver, report_id)

        status_select = wait_for_visible_id(wait, f"assigned-report-status-{report_id}")
        select_status(status_select, next_status)

        fill_input(
            driver,
            f"assigned-report-note-{report_id}",
            f"Selenium status update {uuid4().hex[:8]}",
        )

        click_by_id(driver, wait, f"assigned-report-update-{report_id}")

        wait.until(
            lambda current_driver: (
                get_visible_error_text(current_driver, "operator-error") == ""
                and get_assigned_report_status(current_driver, report_id) == next_status
            ),
            message="Expected assigned report status update to be saved without operator error.",
        )

    # UC-10 Extension 5a:
    # rejected status without motivation is rejected with an operator error.
    def test_uc10_rejection_without_motivation_shows_error(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)
        wait_for_operator_page(wait)

        report_id = get_first_assigned_report_id(driver, wait)

        status_select = wait_for_visible_id(wait, f"assigned-report-status-{report_id}")
        available_values = [
            option.get_attribute("value")
            for option in Select(status_select).options
        ]

        if "Rejected" not in available_values:
            pytest.skip("Rejected status is not available for this assigned report.")

        select_status(status_select, "Rejected")
        fill_input(driver, f"assigned-report-note-{report_id}", "")

        click_by_id(driver, wait, f"assigned-report-update-{report_id}")

        error_message = wait_for_visible_id(wait, "operator-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""

    # UC-10 Main scenario / documented BUG-UC10-UC11-01:
    # assigning a pending report should move it to assigned reports without auth errors.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC10-UC11-01: assigning a pending report can intermittently "
            "return 401 Unauthorized even though the operator UI appears logged in."
        )
    )
    def test_uc10_assign_pending_report_should_move_to_assigned_reports(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)
        wait_for_operator_page(wait)

        pending_row_ids = pending_report_row_ids(driver)

        if not pending_row_ids:
            pytest.skip("No pending report available for assignment.")

        pending_row_id = pending_row_ids[0]
        report_id = get_report_id_from_row_id(pending_row_id, "pending-report-row-")

        click_by_id(driver, wait, f"pending-report-assign-{report_id}")

        wait.until(
            lambda current_driver: (
                get_visible_error_text(current_driver, "operator-error") != ""
                or bool(
                    current_driver.find_elements(
                        By.ID,
                        f"assigned-report-row-{report_id}",
                    )
                )
            ),
            message="Expected assignment to either complete or expose operator error.",
        )

        assert get_visible_error_text(driver, "operator-error") == ""
        assert driver.find_elements(By.ID, f"pending-report-row-{report_id}") == []
        assert driver.find_elements(By.ID, f"assigned-report-row-{report_id}")


class TestOperatorMessages:
    # UC-11 Main scenario:
    # operator sends a non-empty message on an active assigned report conversation.
    def test_uc11_operator_can_send_message_to_citizen(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)
        wait_for_operator_page(wait)

        open_first_messageable_assigned_report_detail(driver, wait)

        wait_for_visible_id(wait, "messages-card")
        wait_for_visible_id(wait, "messages-list")
        wait_for_visible_id(wait, "report-message-form")

        message_body = f"Selenium operator message {uuid4().hex[:8]}"

        fill_input(driver, "report-message-body", message_body)

        click_by_id(driver, wait, "report-message-submit")

        wait.until(
            lambda current_driver: message_body in current_driver.page_source,
            message="Expected the submitted operator message to appear in the thread.",
        )

        assert wait_for_visible_id(wait, "messages-list").is_displayed()
        assert message_body in driver.page_source

    # UC-11 Extension 3a:
    # empty operator message is rejected by browser validation.
    def test_uc11_empty_message_is_rejected(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)
        wait_for_operator_page(wait)

        open_first_messageable_assigned_report_detail(driver, wait)

        message_input = wait_for_visible_id(wait, "report-message-body")

        fill_input(driver, "report-message-body", "")

        click_by_id(driver, wait, "report-message-submit")

        is_invalid = driver.execute_script(
            "return !arguments[0].checkValidity();",
            message_input,
        )

        assert is_invalid is True
        assert wait_for_visible_id(wait, "report-message-body").is_displayed()
        