from __future__ import annotations

from uuid import uuid4

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import (
    OPERATOR_EMAIL,
    OPERATOR_PASSWORD,
    click_by_id,
    fill_input,
    wait_for_visible_id,
)


"""
Selenium acceptance tests for Municipal Operator flows.

Covered official use cases:

- UC-10: Manage report
  - Main scenario:
    Municipal Operator opens the operator dashboard, selects an assigned report
    that is actually manageable, submits a valid status/note update, and receives
    no operator error.
    Covered by: test_uc10_operator_can_update_assigned_report_status

  - Extension 5a:
    Rejected status selected without motivation.
    Covered by: test_uc10_rejection_without_motivation_shows_error

  - Extension 6a:
    Email service unavailable is not forced from Selenium because it requires
    backend/email gateway manipulation. The browser-observable status update
    workflow is covered by the main scenario.

  - Documented BUG-UC10-UC11-01:
    Assigning a pending report can intermittently fail with 401 Unauthorized,
    even though the UI shows an authenticated operator session.
    Covered by: test_uc10_assign_pending_report_should_move_to_assigned_reports
    Marked as implementation_bug.

    This bug test requires at least one pending report visible in the operator
    dashboard. It intentionally uses operator-visible pending data instead of
    creating a citizen report, because citizen-created reports may require an
    admin approval step before becoming assignable by an operator.

- UC-11: Send message to Citizen
  - Main scenario:
    Municipal Operator opens a report detail page with an available messaging
    area, sends a non-empty message, and the message appears in the conversation.
    Covered by: test_uc11_operator_can_send_message_to_citizen

  - Extension 3a:
    Empty message body is rejected by browser validation.
    Covered by: test_uc11_empty_message_is_rejected

  - Extension 4a:
    Email service unavailable is not forced from Selenium. UC-11 requires the
    in-platform message to be delivered; email failure needs backend/email
    service manipulation and is outside browser-only acceptance testing.
"""


PENDING_ROW_XPATH = "//tr[starts-with(@id, 'pending-report-row-')]"
ASSIGNED_ROW_XPATH = "//tr[starts-with(@id, 'assigned-report-row-')]"
DETAIL_LINK_XPATH = "//a[contains(@id, '-open-detail')]"

MANAGEABLE_STATUSES = {"Assigned", "In Progress", "Suspended"}
TERMINAL_STATUSES = {"Resolved", "Rejected"}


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


def get_select_values(select_element) -> list[str]:
    return [
        option.get_attribute("value")
        for option in Select(select_element).options
        if option.get_attribute("value")
    ]


def get_assigned_report_status(driver, report_id: str) -> str:
    status_select = driver.find_element(By.ID, f"assigned-report-status-{report_id}")

    return Select(status_select).first_selected_option.get_attribute("value") or ""


def get_assigned_report_status_values(driver, report_id: str) -> list[str]:
    status_select = driver.find_element(By.ID, f"assigned-report-status-{report_id}")

    return get_select_values(status_select)


def choose_non_terminal_next_status(current_status: str, available_values: list[str]) -> str | None:
    preferred_transitions = {
        "Assigned": ["In Progress", "Suspended"],
        "In Progress": ["Suspended", "Resolved"],
        "Suspended": ["In Progress", "Resolved"],
    }

    for candidate in preferred_transitions.get(current_status, []):
        if candidate in available_values:
            return candidate

    for candidate in available_values:
        if candidate != current_status and candidate not in TERMINAL_STATUSES:
            return candidate

    for candidate in available_values:
        if candidate != current_status:
            return candidate

    return None


def find_manageable_assigned_report(driver, wait) -> tuple[str, str]:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        report_id = get_report_id_from_row_id(row_id, "assigned-report-row-")
        current_status = get_assigned_report_status(driver, report_id)
        available_values = get_assigned_report_status_values(driver, report_id)

        if current_status not in MANAGEABLE_STATUSES:
            continue

        next_status = choose_non_terminal_next_status(current_status, available_values)

        if next_status is not None:
            return report_id, next_status

    raise AssertionError(
        "Expected at least one assigned report in a manageable state "
        "(Assigned, In Progress, or Suspended) with a valid status transition."
    )


def find_assigned_report_with_rejected_option(driver, wait) -> str:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        report_id = get_report_id_from_row_id(row_id, "assigned-report-row-")
        available_values = get_assigned_report_status_values(driver, report_id)

        if "Rejected" in available_values:
            return report_id

    raise AssertionError(
        "Expected at least one assigned report with Rejected status available "
        "for UC-10 extension 5a."
    )


def select_status(driver, report_id: str, status_value: str) -> None:
    status_select = driver.find_element(By.ID, f"assigned-report-status-{report_id}")
    Select(status_select).select_by_value(status_value)


def operator_detail_link_ids(driver) -> list[str]:
    return [
        link.get_attribute("id")
        for link in driver.find_elements(By.XPATH, DETAIL_LINK_XPATH)
        if link.get_attribute("id")
    ]


def open_operator_report_detail_with_message_form(driver, base_url, wait) -> None:
    driver.get(f"{base_url}/operator")
    wait_for_operator_page(wait)

    candidate_link_ids = operator_detail_link_ids(driver)

    assert candidate_link_ids, (
        "Expected at least one operator report detail link in pending or assigned reports."
    )

    for link_id in candidate_link_ids:
        click_by_id(driver, wait, link_id)

        wait.until(EC.url_contains("/reports/"))
        wait_for_visible_id(wait, "report-detail-page")

        if driver.find_elements(By.ID, "report-message-body"):
            wait_for_visible_id(wait, "messages-card")
            wait_for_visible_id(wait, "report-message-form")
            wait_for_visible_id(wait, "report-message-body")
            wait_for_visible_id(wait, "report-message-submit")
            return

        driver.get(f"{base_url}/operator")
        wait_for_operator_page(wait)

    raise AssertionError(
        "Expected at least one operator report detail page with an accessible message form."
    )


class TestOperatorReportManagement:
    # UC-10 Main scenario:
    # operator submits a valid status/note update for a manageable assigned report.
    def test_uc10_operator_can_update_assigned_report_status(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)
        wait_for_operator_page(wait)

        report_id, next_status = find_manageable_assigned_report(driver, wait)

        select_status(driver, report_id, next_status)

        fill_input(
            driver,
            f"assigned-report-note-{report_id}",
            f"Selenium status update {uuid4().hex[:8]}",
        )

        click_by_id(driver, wait, f"assigned-report-update-{report_id}")

        wait.until(
            lambda current_driver: get_visible_error_text(
                current_driver,
                "operator-error",
            )
            == "",
            message="Expected assigned report status update to be saved without operator error.",
        )

        assert get_assigned_report_status(driver, report_id) == next_status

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

        report_id = find_assigned_report_with_rejected_option(driver, wait)

        select_status(driver, report_id, "Rejected")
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

        assert pending_row_ids, (
            "Expected at least one pending report available for assignment. "
            "This implementation_bug test requires seed data with an operator-visible pending report."
        )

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
    # operator sends a non-empty message on a report conversation.
    def test_uc11_operator_can_send_message_to_citizen(
        self,
        driver,
        base_url,
        wait,
    ):
        login_as_operator(driver, base_url, wait)

        open_operator_report_detail_with_message_form(driver, base_url, wait)

        message_body = f"Selenium operator message {uuid4().hex[:8]}"

        fill_input(driver, "report-message-body", message_body)

        click_by_id(driver, wait, "report-message-submit")

        wait.until(
            lambda current_driver: message_body in current_driver.page_source,
            message="Expected the submitted operator message to appear in the thread.",
        )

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

        open_operator_report_detail_with_message_form(driver, base_url, wait)

        message_input = wait_for_visible_id(wait, "report-message-body")

        fill_input(driver, "report-message-body", "")

        click_by_id(driver, wait, "report-message-submit")

        is_invalid = driver.execute_script(
            "return !arguments[0].checkValidity();",
            message_input,
        )

        assert is_invalid is True
        assert wait_for_visible_id(wait, "report-message-body").is_displayed()