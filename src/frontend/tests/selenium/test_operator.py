from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import (
    CITIZEN_EMAIL,
    CITIZEN_PASSWORD,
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

  - Extension 5a / documented BUG-UC10-01:
    Pending Approval reports should be rejectable with mandatory motivation.
    The frontend currently exposes Assign for pending reports, but no status
    control/note/update flow to select Rejected directly from the pending list.
    Covered by:
      test_uc10_pending_report_should_expose_reject_action_with_motivation
    Marked as implementation_bug.

  - Extension 6a:
    Email service unavailable is not forced from Selenium because it requires
    backend/email gateway manipulation. The browser-observable status update
    workflow is covered by the main scenario.

  - Documented BUG-UC10-UC11-01:
    Assigning a pending report can intermittently fail with 401 Unauthorized,
    even though the UI shows an authenticated operator session.
    Covered by: test_uc10_assign_pending_report_should_move_to_assigned_reports
    Marked as implementation_bug.

    The bug is named UC-10/UC-11 because the failure happens in the UC-10
    assignment workflow, but it can also block UC-11 when the operator needs an
    assigned/manageable report before sending a message to the citizen.

    The bug-evidence tests force their own precondition: if no pending report is
    visible to the operator, they create a citizen report in the operator's
    category, then return as operator and exercise the pending-report workflow.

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
MESSAGE_BODY_XPATH = "//*[starts-with(@id, 'message-item-') and contains(@id, '-body')]"

MANAGEABLE_STATUSES = {"Assigned", "In Progress", "Suspended"}
TERMINAL_STATUSES = {"Resolved", "Rejected"}
BUG_SETUP_TITLE_PREFIX = "Selenium pending assign"


PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR"
    b"\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
    b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01"
    b"\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def create_png_file(tmp_path: Path, name: str = "operator-pending-report.png") -> Path:
    path = tmp_path / name
    path.write_bytes(PNG_BYTES)
    return path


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


def login_as_citizen(driver, base_url, wait) -> None:
    login_with_credentials(
        driver=driver,
        base_url=base_url,
        wait=wait,
        identifier=CITIZEN_EMAIL,
        password=CITIZEN_PASSWORD,
        expected_url_part="dashboard",
    )


def clear_browser_session(driver) -> None:
    driver.execute_script("window.localStorage.clear();")
    driver.execute_script("window.sessionStorage.clear();")
    driver.delete_all_cookies()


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


def ensure_operator_dashboard(driver, base_url, wait) -> None:
    driver.get(f"{base_url}/operator")

    try:
        wait_for_operator_page(wait)
        return
    except TimeoutException:
        clear_browser_session(driver)

    login_as_operator(driver, base_url, wait)
    wait_for_operator_page(wait)


def wait_for_assigned_rows(wait):
    return wait.until(
        lambda driver: assigned_report_rows(driver),
        message="Expected at least one assigned report in the operator dashboard.",
    )


def pending_report_row_ids(driver) -> list[str]:
    return [
        row.get_attribute("id")
        for row in pending_report_rows(driver)
        if row.get_attribute("id")
    ]


def assigned_report_row_ids(driver) -> list[str]:
    return [
        row.get_attribute("id")
        for row in assigned_report_rows(driver)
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


def is_bug_setup_report(driver, row_id: str) -> bool:
    title_cells = driver.find_elements(By.ID, f"{row_id}-title")

    if not title_cells:
        return False

    return title_cells[0].text.strip().startswith(BUG_SETUP_TITLE_PREFIX)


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


def choose_valid_next_status(
    current_status: str,
    available_values: list[str],
) -> str | None:
    preferred_transitions = {
        "Assigned": ["In Progress", "Suspended"],
        "In Progress": ["Suspended"],
        "Suspended": ["In Progress"],
    }

    for candidate in preferred_transitions.get(current_status, []):
        if candidate in available_values:
            return candidate

    for candidate in available_values:
        if candidate != current_status and candidate not in TERMINAL_STATUSES:
            return candidate

    return None


def find_manageable_assigned_report(driver, wait) -> tuple[str, str]:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        if is_bug_setup_report(driver, row_id):
            continue

        report_id = get_report_id_from_row_id(row_id, "assigned-report-row-")
        current_status = get_assigned_report_status(driver, report_id)
        available_values = get_assigned_report_status_values(driver, report_id)

        if current_status not in MANAGEABLE_STATUSES:
            continue

        next_status = choose_valid_next_status(
            current_status,
            available_values,
        )

        if next_status is not None:
            return report_id, next_status

    raise AssertionError(
        "Expected at least one non-test assigned report in a manageable state "
        "(Assigned, In Progress, or Suspended) with a valid status transition."
    )


def find_assigned_report_with_rejected_option(driver, wait) -> str:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        if is_bug_setup_report(driver, row_id):
            continue

        report_id = get_report_id_from_row_id(row_id, "assigned-report-row-")
        available_values = get_assigned_report_status_values(driver, report_id)

        if "Rejected" in available_values:
            return report_id

    raise AssertionError(
        "Expected at least one non-test assigned report with Rejected status available "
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


def get_operator_category_name(driver, wait) -> str:
    wait_for_assigned_rows(wait)

    for row_id in assigned_report_row_ids(driver):
        category_cells = driver.find_elements(By.ID, f"{row_id}-category")

        if category_cells:
            category_name = category_cells[0].text.strip()

            if category_name:
                return category_name

    raise AssertionError(
        "Expected at least one assigned report category to infer the operator category."
    )


def wait_for_category_options(wait) -> None:
    wait.until(
        lambda driver: len(
            Select(driver.find_element(By.ID, "report-category")).options
        )
        > 0,
        message="Expected at least one category option in the new-report form.",
    )


def select_report_category_by_visible_text(driver, category_name: str) -> None:
    category_select = Select(driver.find_element(By.ID, "report-category"))

    for option in category_select.options:
        if option.text.strip() == category_name:
            category_select.select_by_visible_text(option.text)
            return

    available_options = [option.text.strip() for option in category_select.options]

    raise AssertionError(
        f"Expected citizen report category {category_name!r} to exist. "
        f"Available categories: {available_options}"
    )


def create_pending_report_for_operator_category(
    driver,
    base_url,
    wait,
    tmp_path,
    category_name: str,
) -> str:
    login_as_citizen(driver, base_url, wait)

    driver.get(f"{base_url}/reports/new")

    wait_for_visible_id(wait, "new-report-page")
    wait_for_visible_id(wait, "new-report-form")
    wait_for_category_options(wait)

    title = f"{BUG_SETUP_TITLE_PREFIX} {uuid4().hex[:8]}"
    photo_path = create_png_file(tmp_path, "pending-assign-photo.png")

    fill_input(driver, "report-title", title)
    fill_input(driver, "report-description", "Report created to exercise UC-10 assignment.")
    fill_input(driver, "report-latitude", "45.070300")
    fill_input(driver, "report-longitude", "7.686900")

    select_report_category_by_visible_text(driver, category_name)

    driver.find_element(By.ID, "report-photos").send_keys(str(photo_path))

    wait_for_visible_id(wait, "new-report-selected-photos")

    click_by_id(driver, wait, "new-report-submit")

    wait.until(EC.url_contains("/reports/"))
    wait_for_visible_id(wait, "report-detail-page")

    assert wait_for_visible_id(wait, "report-detail-title").text.strip() == title

    return title


def find_pending_report_id_by_title(driver, wait, title: str) -> str:
    def matching_pending_report_id(current_driver):
        rows = pending_report_rows(current_driver)

        for row in rows:
            row_id = row.get_attribute("id")

            if row_id and title in row.text:
                return get_report_id_from_row_id(row_id, "pending-report-row-")

        return False

    return wait.until(
        matching_pending_report_id,
        message=f"Expected pending report with title {title!r} to be visible to operator.",
    )


def force_operator_visible_pending_report(
    driver,
    base_url,
    wait,
    tmp_path,
) -> str:
    login_as_operator(driver, base_url, wait)
    wait_for_operator_page(wait)

    existing_pending_row_ids = pending_report_row_ids(driver)

    if existing_pending_row_ids:
        return get_report_id_from_row_id(
            existing_pending_row_ids[0],
            "pending-report-row-",
        )

    operator_category_name = get_operator_category_name(driver, wait)

    clear_browser_session(driver)

    pending_title = create_pending_report_for_operator_category(
        driver=driver,
        base_url=base_url,
        wait=wait,
        tmp_path=tmp_path,
        category_name=operator_category_name,
    )

    clear_browser_session(driver)

    login_as_operator(driver, base_url, wait)
    wait_for_operator_page(wait)

    return find_pending_report_id_by_title(driver, wait, pending_title)


def open_operator_report_detail_with_message_form(driver, base_url, wait) -> None:
    ensure_operator_dashboard(driver, base_url, wait)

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

        ensure_operator_dashboard(driver, base_url, wait)

    raise AssertionError(
        "Expected at least one operator report detail page with an accessible message form."
    )


def wait_for_message_body(wait, message_body: str) -> None:
    def message_is_visible(driver):
        message_bodies = driver.find_elements(By.XPATH, MESSAGE_BODY_XPATH)

        for message in message_bodies:
            if message.text.strip() == message_body:
                return True

        return False

    wait.until(
        message_is_visible,
        message=f"Expected message body {message_body!r} to appear in the thread.",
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
            lambda current_driver: (
                get_visible_error_text(current_driver, "operator-error") != ""
                or get_assigned_report_status(current_driver, report_id) == next_status
            ),
            message="Expected assigned report status update to complete or expose an error.",
        )

        assert get_visible_error_text(driver, "operator-error") == ""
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

        wait_for_message_body(wait, message_body)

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


class TestOperatorImplementationBugs:
    # UC-10 Extension 5a / documented BUG-UC10-01:
    # a pending report should be rejectable with mandatory motivation, but the
    # frontend only exposes Assign for pending reports.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC10-01: pending reports cannot be rejected from the operator "
            "frontend. The UI exposes Assign but no status control to select "
            "Rejected and provide the mandatory motivation required by UC-10."
        )
    )
    def test_uc10_pending_report_should_expose_reject_action_with_motivation(
        self,
        driver,
        base_url,
        wait,
        tmp_path,
    ):
        report_id = force_operator_visible_pending_report(
            driver=driver,
            base_url=base_url,
            wait=wait,
            tmp_path=tmp_path,
        )

        pending_row = wait_for_visible_id(wait, f"pending-report-row-{report_id}")

        assert pending_row.is_displayed()

        status_controls = driver.find_elements(
            By.ID,
            f"pending-report-status-{report_id}",
        )
        note_controls = driver.find_elements(
            By.ID,
            f"pending-report-note-{report_id}",
        )
        update_buttons = driver.find_elements(
            By.ID,
            f"pending-report-update-{report_id}",
        )

        assert status_controls, (
            "Expected pending report to expose a status control so the operator "
            "can select Rejected according to UC-10."
        )
        assert note_controls, (
            "Expected pending report to expose a motivation/note field for rejection."
        )
        assert update_buttons, (
            "Expected pending report to expose an update/reject submit button."
        )

        Select(status_controls[0]).select_by_value("Rejected")
        fill_input(driver, f"pending-report-note-{report_id}", "")

        click_by_id(driver, wait, f"pending-report-update-{report_id}")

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
        tmp_path,
    ):
        report_id = force_operator_visible_pending_report(
            driver=driver,
            base_url=base_url,
            wait=wait,
            tmp_path=tmp_path,
        )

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