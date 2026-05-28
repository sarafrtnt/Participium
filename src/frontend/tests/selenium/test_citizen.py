from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from conftest import (
    click_by_id,
    fill_input,
    wait_for_visible_id,
)


"""
Selenium acceptance tests for authenticated citizen flows.

Covered official use cases:

- UC-03: Submit report
  - Main scenario:
    Authenticated citizen opens the new-report form, enters category, title,
    description, coordinates and one valid photo, submits the report, and reaches
    the created report detail page.
    Covered by: test_uc03_citizen_can_submit_new_report

  - Extension 3a / 6a:
    Missing required title/photo are rejected by browser validation.
    Covered by: test_uc03_missing_required_fields_are_rejected_by_browser_validation

  - Extension 6b:
    More than three photos attached.
    Expected behavior: the system asks the citizen to reduce the number of
    attached photos before submitting.
    Covered by: test_uc03_more_than_three_photos_should_block_submission
    Marked as implementation_bug because the current UI automatically keeps the
    first 3 photos instead of asking the citizen to manually reduce the selection.
    This is a partial specification mismatch rather than a severe functional failure.

- UC-07: Follow report
  - Main scenario:
    Authenticated citizen follows/unfollows a public report and receives
    immediate visible confirmation that the follow state changed.
    Covered by: test_uc07_citizen_can_follow_and_unfollow_report
    Marked as implementation_bug because the follow action can leave the report
    detail UI stale after the click.

  - Extension 3b:
    Unauthenticated visitor is not offered the Follow action.
    Covered by: test_uc07_unauthenticated_visitor_cannot_follow_report

- UC-12: Reply to Municipal Operator message
  - Main scenario:
    Citizen opens an accessible report conversation and sends a non-empty reply.
    Covered by: test_uc12_citizen_can_reply_to_message_thread

  - Extension 3a:
    Empty reply is rejected by browser validation.
    Covered by: test_uc12_empty_reply_is_rejected

- UC-15: Manage citizen profile
  - Main scenario:
    Citizen updates editable profile fields and email-notification preference.
    Covered by: test_uc15_citizen_can_update_profile_and_restore_original_values

  - Extension 4a:
    Invalid profile picture should be rejected.
    Covered by: test_uc15_invalid_profile_picture_should_be_rejected
    Marked as implementation_bug because the current implementation accepts or
    ignores an invalid .txt upload instead of showing a validation error.

  - Extension 4b:
    Unsaved profile changes are not applied if the citizen leaves/reloads the
    profile page without clicking Save.
    Covered by: test_uc15_unsaved_profile_changes_are_not_applied
"""


MY_REPORT_ROW_XPATH = "//tr[starts-with(@id, 'my-report-row-')]"


PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR"
    b"\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
    b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01"
    b"\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def create_png_file(tmp_path: Path, name: str = "report.png") -> Path:
    path = tmp_path / name
    path.write_bytes(PNG_BYTES)
    return path


def create_text_file(tmp_path: Path, name: str = "not-an-image.txt") -> Path:
    path = tmp_path / name
    path.write_text("not an image", encoding="utf-8")
    return path


def public_report_rows(driver):
    return driver.find_elements(
        By.XPATH,
        "//tr[starts-with(@id, 'public-report-row-')]",
    )


def wait_for_public_rows(wait):
    return wait.until(
        lambda driver: public_report_rows(driver),
        message="Expected at least one public report row.",
    )


def my_report_rows(driver):
    return driver.find_elements(By.XPATH, MY_REPORT_ROW_XPATH)


def wait_for_my_reports(wait):
    return wait.until(
        lambda driver: my_report_rows(driver),
        message="Expected at least one citizen report in the dashboard.",
    )


def citizen_report_row_ids(driver) -> list[str]:
    return [
        row.get_attribute("id")
        for row in my_report_rows(driver)
        if row.get_attribute("id")
    ]


def get_input_value(driver, element_id: str) -> str:
    return driver.find_element(By.ID, element_id).get_attribute("value") or ""


def wait_for_input_value(wait, element_id: str, expected_value: str) -> None:
    wait.until(
        lambda driver: get_input_value(driver, element_id) == expected_value,
        message=f"Expected {element_id} value to become {expected_value!r}.",
    )


def set_checkbox(driver, element_id: str, checked: bool) -> None:
    checkbox = driver.find_element(By.ID, element_id)

    if checkbox.is_selected() != checked:
        driver.execute_script("arguments[0].click();", checkbox)


def button_text(driver, element_id: str) -> str:
    return driver.find_element(By.ID, element_id).text.strip().lower()


def wait_for_follow_state(wait, expected_prefix: str) -> None:
    wait.until(
        lambda driver: button_text(driver, "follow-button").startswith(expected_prefix),
        message=f"Expected follow button text to start with {expected_prefix!r}.",
    )


def wait_for_category_options(driver, wait) -> None:
    wait.until(
        lambda current_driver: len(
            Select(current_driver.find_element(By.ID, "report-category")).options
        )
        > 0,
        message="Expected at least one category option in the new-report form.",
    )


def open_first_public_report(driver, base_url, wait) -> str:
    driver.get(f"{base_url}/")

    first_row = wait_for_public_rows(wait)[0]
    row_id = first_row.get_attribute("id")
    expected_title = driver.find_element(By.ID, f"{row_id}-title").text.strip()

    click_by_id(driver, wait, f"{row_id}-open-link")

    wait.until(EC.url_contains("/reports/"))
    wait_for_visible_id(wait, "report-detail-page")

    return expected_title


def page_has_message_form(driver) -> bool:
    return bool(driver.find_elements(By.ID, "report-message-body"))


def wait_for_message_form(wait) -> None:
    wait_for_visible_id(wait, "messages-card")
    wait_for_visible_id(wait, "report-message-form")
    wait_for_visible_id(wait, "report-message-body")
    wait_for_visible_id(wait, "report-message-submit")


def open_first_citizen_report_with_existing_message_thread(
    driver,
    base_url,
    wait,
) -> None:
    """
    Opens a report detail page where the citizen can use the message form.

    Primary path:
    - Use the citizen dashboard and open a non-pending report.

    Fallback path:
    - If the dashboard has no visible citizen report rows in the current seed/run,
      open the first public report and use it only if the message form is available.

    This keeps UC-12 focused on browser-observable message validation instead of
    failing early because the dashboard seed data is temporarily empty.
    """
    driver.get(f"{base_url}/dashboard")

    wait_for_visible_id(wait, "dashboard-page")

    try:
        wait_for_my_reports(wait)

        row_ids = citizen_report_row_ids(driver)

        for row_id in row_ids:
            status_cells = driver.find_elements(By.ID, f"{row_id}-status")
            status_text = status_cells[0].text.strip().lower() if status_cells else ""

            # Pending reports usually do not have an operator/admin recipient yet.
            if "pending approval" in status_text:
                continue

            click_by_id(driver, wait, f"{row_id}-open-link")

            wait.until(EC.url_contains("/reports/"))
            wait_for_visible_id(wait, "report-detail-page")

            if page_has_message_form(driver):
                wait_for_message_form(wait)
                return

            driver.get(f"{base_url}/dashboard")
            wait_for_visible_id(wait, "dashboard-page")
            wait_for_my_reports(wait)

    except TimeoutException:
        pass

    open_first_public_report(driver, base_url, wait)

    if page_has_message_form(driver):
        wait_for_message_form(wait)
        return

    raise AssertionError(
        "Expected at least one accessible report detail page with a citizen message form."
    )


class TestCitizenReportSubmission:
    # UC-03 Main scenario:
    # citizen submits a valid report with required fields, coordinates and one photo.
    def test_uc03_citizen_can_submit_new_report(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
        tmp_path,
    ):
        login_as_citizen()

        driver.get(f"{base_url}/reports/new")

        wait_for_visible_id(wait, "new-report-page")
        wait_for_visible_id(wait, "new-report-form")
        wait_for_visible_id(wait, "new-report-map-section")
        wait_for_visible_id(wait, "new-report-map")

        title = f"Selenium report {uuid4().hex[:8]}"
        photo_path = create_png_file(tmp_path, "valid-report-photo.png")

        fill_input(driver, "report-title", title)
        fill_input(driver, "report-description", "Selenium generated report description.")
        fill_input(driver, "report-latitude", "45.070300")
        fill_input(driver, "report-longitude", "7.686900")

        wait_for_category_options(driver, wait)
        Select(driver.find_element(By.ID, "report-category")).select_by_index(0)

        driver.find_element(By.ID, "report-photos").send_keys(str(photo_path))

        selected_photos = wait_for_visible_id(wait, "new-report-selected-photos")
        assert "1" in selected_photos.text

        click_by_id(driver, wait, "new-report-submit")

        wait.until(EC.url_contains("/reports/"))
        wait_for_visible_id(wait, "report-detail-page")

        assert wait_for_visible_id(wait, "report-detail-title").text.strip() == title
        assert wait_for_visible_id(wait, "report-detail-status").text.strip() != ""
        assert wait_for_visible_id(wait, "report-detail-photos-card").is_displayed()

    # UC-03 Extension 3a / 6a:
    # missing required title and photo are rejected by browser validation.
    def test_uc03_missing_required_fields_are_rejected_by_browser_validation(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
    ):
        login_as_citizen()

        driver.get(f"{base_url}/reports/new")

        wait_for_visible_id(wait, "new-report-page")
        wait_for_visible_id(wait, "new-report-form")

        title_input = wait_for_visible_id(wait, "report-title")
        photos_input = wait_for_visible_id(wait, "report-photos")

        assert driver.execute_script(
            "return arguments[0].checkValidity();",
            title_input,
        ) is False

        assert driver.execute_script(
            "return arguments[0].checkValidity();",
            photos_input,
        ) is False

    # UC-03 Extension 6b / documented BUG-UC03-01:
    # more than 3 photos should block submission instead of silently truncating to 3.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC03-01: partial mismatch with UC-03 extension 6b. "
            "When more than 3 photos are selected, the frontend automatically keeps "
            "the first 3 instead of requiring the citizen to manually reduce the selection."
        )
    )
    def test_uc03_more_than_three_photos_should_block_submission(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
        tmp_path,
    ):
        login_as_citizen()

        driver.get(f"{base_url}/reports/new")

        wait_for_visible_id(wait, "new-report-page")

        title = f"Too many photos {uuid4().hex[:8]}"
        photo_paths = [
            create_png_file(tmp_path, f"photo-{index}.png")
            for index in range(4)
        ]

        fill_input(driver, "report-title", title)
        fill_input(driver, "report-description", "Report with too many photos.")
        fill_input(driver, "report-latitude", "45.070300")
        fill_input(driver, "report-longitude", "7.686900")

        driver.find_element(By.ID, "report-photos").send_keys(
            "\n".join(str(path) for path in photo_paths)
        )

        error_message = wait_for_visible_id(wait, "new-report-error")
        selected_photos = wait_for_visible_id(wait, "new-report-selected-photos")

        assert "at most 3 photos" in error_message.text
        assert "Selected photos: 0" in selected_photos.text

        click_by_id(driver, wait, "new-report-submit")

        assert "/reports/new" in driver.current_url


class TestCitizenFollow:
    # UC-07 Main scenario / documented BUG-UC07-01:
    # authenticated citizen should receive immediate visible confirmation after follow toggle.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC07-01: after a Follow/Unfollow click, the request can succeed "
            "but the report detail UI remains stale."
        )
    )
    def test_uc07_citizen_can_follow_and_unfollow_report(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
    ):
        login_as_citizen()

        expected_title = open_first_public_report(driver, base_url, wait)

        assert wait_for_visible_id(wait, "report-detail-title").text.strip() == expected_title
        wait_for_visible_id(wait, "follow-button")
        wait_for_visible_id(wait, "report-detail-followers-value")

        initial_button_text = button_text(driver, "follow-button")
        initial_followers = int(
            wait_for_visible_id(wait, "report-detail-followers-value").text.strip()
        )

        if initial_button_text.startswith("follow"):
            expected_next_state = "unfollow"
        else:
            expected_next_state = "follow"

        click_by_id(driver, wait, "follow-button")

        # Expected UC-07 behavior: the button state should change immediately,
        # without requiring a manual page refresh.
        wait_for_follow_state(wait, expected_next_state)

        followers_after_toggle = int(
            wait_for_visible_id(wait, "report-detail-followers-value").text.strip()
        )

        assert followers_after_toggle >= 0
        assert followers_after_toggle != initial_followers or expected_next_state in button_text(
            driver,
            "follow-button",
        )

    # UC-07 Extension 3b:
    # unauthenticated visitor cannot see the follow action on report detail.
    def test_uc07_unauthenticated_visitor_cannot_follow_report(
        self,
        driver,
        base_url,
        wait,
    ):
        open_first_public_report(driver, base_url, wait)

        assert driver.find_elements(By.ID, "follow-button") == []


class TestCitizenMessages:
    # UC-12 Main scenario:
    # citizen sends a non-empty reply in an existing accessible report conversation.
    def test_uc12_citizen_can_reply_to_message_thread(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
    ):
        login_as_citizen()

        open_first_citizen_report_with_existing_message_thread(driver, base_url, wait)

        message_body = f"Selenium reply {uuid4().hex[:8]}"

        fill_input(driver, "report-message-body", message_body)

        click_by_id(driver, wait, "report-message-submit")

        wait.until(
            lambda current_driver: message_body in current_driver.page_source,
            message="Expected the submitted message body to appear in the thread.",
        )

        assert message_body in driver.page_source

    # UC-12 Extension 3a:
    # empty reply is rejected by browser validation before submission.
    def test_uc12_empty_reply_is_rejected(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
    ):
        login_as_citizen()

        open_first_citizen_report_with_existing_message_thread(driver, base_url, wait)

        message_input = wait_for_visible_id(wait, "report-message-body")
        fill_input(driver, "report-message-body", "")

        click_by_id(driver, wait, "report-message-submit")

        is_invalid = driver.execute_script(
            "return !arguments[0].checkValidity();",
            message_input,
        )

        assert is_invalid is True
        assert wait_for_visible_id(wait, "report-message-body").is_displayed()


class TestCitizenProfile:
    # UC-15 Main scenario:
    # citizen updates editable profile fields and email-notification preference,
    # then restores the original seed values to keep later tests repeatable.
    def test_uc15_citizen_can_update_profile_and_restore_original_values(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
    ):
        login_as_citizen()

        driver.get(f"{base_url}/dashboard")

        wait_for_visible_id(wait, "dashboard-page")
        wait_for_visible_id(wait, "profile-form")

        fields = [
            "profile-username",
            "profile-first-name",
            "profile-last-name",
        ]

        original_values = {
            field_id: get_input_value(driver, field_id)
            for field_id in fields
        }
        original_notifications = driver.find_element(
            By.ID,
            "profile-email-notifications",
        ).is_selected()

        new_values = {
            "profile-username": f"{original_values['profile-username']}_{uuid4().hex[:6]}",
            "profile-first-name": f"{original_values['profile-first-name']}Selenium",
            "profile-last-name": f"{original_values['profile-last-name']}Test",
        }

        try:
            for field_id, value in new_values.items():
                fill_input(driver, field_id, value)
                wait_for_input_value(wait, field_id, value)

            set_checkbox(
                driver,
                "profile-email-notifications",
                not original_notifications,
            )

            click_by_id(driver, wait, "profile-save")

            assert wait_for_visible_id(wait, "profile-success").is_displayed()

            for field_id, value in new_values.items():
                assert get_input_value(driver, field_id) == value

            assert driver.find_element(
                By.ID,
                "profile-email-notifications",
            ).is_selected() != original_notifications

        finally:
            for field_id, value in original_values.items():
                fill_input(driver, field_id, value)
                wait_for_input_value(wait, field_id, value)

            set_checkbox(
                driver,
                "profile-email-notifications",
                original_notifications,
            )

            click_by_id(driver, wait, "profile-save")
            wait_for_visible_id(wait, "profile-success")

    # UC-15 Extension 4b:
    # if the citizen leaves/reloads the profile page without saving,
    # the temporary profile change must not be applied.
    def test_uc15_unsaved_profile_changes_are_not_applied(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
    ):
        login_as_citizen()

        driver.get(f"{base_url}/dashboard")

        wait_for_visible_id(wait, "dashboard-page")
        wait_for_visible_id(wait, "profile-form")

        original_first_name = get_input_value(driver, "profile-first-name")
        temporary_first_name = f"Temporary Selenium {uuid4().hex[:8]}"

        fill_input(driver, "profile-first-name", temporary_first_name)
        wait_for_input_value(wait, "profile-first-name", temporary_first_name)

        # Simulates cancelling/leaving the edit: no Save click is performed.
        driver.refresh()

        wait_for_visible_id(wait, "dashboard-page")
        wait_for_visible_id(wait, "profile-form")

        assert get_input_value(driver, "profile-first-name") == original_first_name

    # UC-15 Extension 4a / documented BUG-UC15-01:
    # invalid profile picture upload should show a validation error.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC15-01: invalid profile picture files such as .txt are accepted "
            "instead of being rejected with an error message."
        )
    )
    def test_uc15_invalid_profile_picture_should_be_rejected(
        self,
        driver,
        base_url,
        wait,
        login_as_citizen,
        tmp_path,
    ):
        login_as_citizen()

        driver.get(f"{base_url}/dashboard")

        wait_for_visible_id(wait, "profile-form")

        invalid_file = create_text_file(tmp_path, "invalid-profile-picture.txt")

        driver.find_element(By.ID, "profile-picture").send_keys(str(invalid_file))

        click_by_id(driver, wait, "profile-save")

        error_message = wait_for_visible_id(wait, "dashboard-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""