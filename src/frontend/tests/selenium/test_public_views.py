from __future__ import annotations

import csv
import time
from pathlib import Path

import pytest
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from urllib.parse import parse_qs, urlparse

from conftest import (
    click_by_id,
    wait_for_visible_id,
)


"""
Selenium acceptance tests for public visitor flows.

Covered official use cases:

- UC-04: Browse reports on map
  - Main scenario:
    Visitor opens the public portal, sees the public map, sees at least one
    report marker, and opens the related report detail from the public report
    view.
    Covered by: test_uc04_browse_reports_on_map_and_open_report

  - Note:
    The Leaflet popup interaction is not asserted directly because it is fragile
    in Selenium/browser automation. The test verifies the stable user-visible
    behavior required by the use case: map rendered, marker present, and related
    report detail accessible from the public view.

  - Extension 2a: Map tiles unavailable.
    Not forced directly because Selenium acceptance tests should not manipulate
    external OpenStreetMap availability or network conditions. The test still
    verifies that the map container is rendered under normal runtime conditions.

  - Extension 3a: No reports in the visible area.
    Not forced directly because the map visible-area state depends on runtime
    map interaction and seeded report coordinates. Empty report-list behavior is
    exercised at table/filter level by UC-05 no-result scenarios.

- UC-05: Search and filter reports
  - Main scenario:
    Visitor applies category, status, date, and sorting filters. The public
    table and export URL should reflect the selected filters.
    Covered by: test_uc05_filter_reports_by_category_status_date_and_sort

  - Main scenario, status-specific check:
    Visitor applies a real status filter different from the currently visible
    row status. The visible rows should either all match the selected status or
    become empty if no report matches.
    Covered by: test_uc05_filter_reports_by_status_updates_visible_rows

  - Main scenario, category-specific check:
    Visitor applies a real category filter different from the currently visible
    row category. The visible rows should either all match the selected category
    or become empty if no report matches.
    Covered by: test_uc05_filter_reports_by_category_updates_visible_rows

  - Extension 4a / documented BUG-UC05-01:
    No reports match the selected filters.
    Expected behavior: the system displays an empty result state and does not
    show stale/global statistics for the filtered view.
    Covered by: test_uc05_no_matching_filters_should_clear_public_view
    Marked as implementation_bug because the current public statistics value can
    remain stale/global instead of becoming 0.

- UC-06: View report details
  - Main scenario:
    Visitor opens a public report detail page and sees complete public report
    data: title, description, category, status, metadata, map, photos, and
    status history.
    Covered by: test_uc06_open_report_detail_from_public_table

  - Extension 2a: Report no longer available.
    Covered by: test_uc06_unavailable_report_shows_error

- UC-08: Export reports CSV
  - Main scenario:
    Visitor exports the currently visible public report list as CSV.
    Covered by: test_uc08_export_visible_reports_csv

  - Extension 2a / documented BUG-UC08-01:
    Result set is empty.
    Expected behavior: the system informs the visitor that there are no reports
    to export and does not create a misleading empty CSV.
    Covered by: test_uc08_empty_result_export_should_not_create_csv
    Marked as implementation_bug because the current implementation can download
    a header-only CSV.

- UC-09: View public statistics
  - Main scenario:
    Visitor sees public category statistics and trend statistics.
    Covered by: test_uc09_view_public_statistics

  - Main scenario / documented BUG-UC09-02:
    Visitor changes trend granularity and the trend statistics should remain
    consistent with existing public reports.
    Covered by: test_uc09_trend_granularity_should_keep_trend_statistics
    Marked as implementation_bug because after changing granularity the trend
    list can intermittently become empty.

  - Extension 3a / documented BUG-UC09-01:
    No data for the selected period.
    Not fully forced through Selenium because the public statistics UI exposes
    trend granularity selection, but no independent date-period filter for
    statistics and no dedicated empty-state message for this extension.
"""


PUBLIC_ROW_XPATH = "//tr[starts-with(@id, 'public-report-row-')]"
PUBLIC_CATEGORY_STAT_XPATH = "//li[starts-with(@id, 'public-category-stat-')]"
PUBLIC_TREND_STAT_XPATH = "//li[starts-with(@id, 'public-trend-stat-')]"

PLACEHOLDER_FILTER_OPTIONS = {
    "",
    "All",
    "All public statuses",
    "All statuses",
    "All categories",
}


def public_report_rows(driver):
    return driver.find_elements(By.XPATH, PUBLIC_ROW_XPATH)


def wait_for_public_rows(wait):
    return wait.until(
        lambda driver: public_report_rows(driver),
        message="Expected at least one public report row.",
    )


def get_cell_text(driver, row_id: str, cell_name: str) -> str:
    return driver.find_element(By.ID, f"{row_id}-{cell_name}").text.strip()


def select_option_by_visible_text(select_element, visible_text: str) -> None:
    select = Select(select_element)

    for option in select.options:
        if option.text.strip() == visible_text:
            select.select_by_visible_text(option.text)
            return

    available = [option.text.strip() for option in select.options]

    raise AssertionError(
        f"Option {visible_text!r} not found. Available options: {available}"
    )


def select_first_different_option(select_element, current_text: str) -> str:
    select = Select(select_element)

    for option in select.options:
        option_text = option.text.strip()

        if option_text in PLACEHOLDER_FILTER_OPTIONS:
            continue

        if option_text != current_text:
            select.select_by_visible_text(option_text)
            return option_text

    pytest.skip(f"No alternative real option available different from {current_text!r}.")


def set_datetime_value(driver, element_id: str, value: str) -> None:
    field = driver.find_element(By.ID, element_id)

    driver.execute_script(
        """
        const element = arguments[0];
        const value = arguments[1];
        const setter = Object.getOwnPropertyDescriptor(
            window.HTMLInputElement.prototype,
            "value"
        ).set;
        setter.call(element, value);
        element.dispatchEvent(new Event("input", { bubbles: true }));
        element.dispatchEvent(new Event("change", { bubbles: true }));
        """,
        field,
        value,
    )


def wait_until_rows_match_filters(
    wait,
    *,
    expected_category: str,
    expected_status: str,
):
    def rows_are_filtered(driver):
        try:
            rows = public_report_rows(driver)

            if not rows:
                return False

            for row in rows:
                row_id = row.get_attribute("id")
                category = get_cell_text(driver, row_id, "category")
                status = get_cell_text(driver, row_id, "status")

                if category != expected_category or status != expected_status:
                    return False

            return rows

        except StaleElementReferenceException:
            return False

    return wait.until(
        rows_are_filtered,
        message="Expected visible public rows to match selected filters.",
    )


def wait_until_rows_match_single_filter(
    wait,
    *,
    cell_name: str,
    expected_value: str,
):
    def rows_are_consistent_with_filter(driver):
        try:
            rows = public_report_rows(driver)

            # Empty result is valid for a restrictive filter.
            if not rows:
                return True

            for row in rows:
                row_id = row.get_attribute("id")
                actual_value = get_cell_text(driver, row_id, cell_name)

                if actual_value != expected_value:
                    return False

            return True

        except StaleElementReferenceException:
            return False

    return wait.until(
        rows_are_consistent_with_filter,
        message=(
            f"Expected public table rows to match selected {cell_name} filter "
            f"{expected_value!r}."
        ),
    )


def assert_rows_match_single_filter(
    driver,
    *,
    cell_name: str,
    expected_value: str,
) -> None:
    for row in public_report_rows(driver):
        row_id = row.get_attribute("id")
        assert get_cell_text(driver, row_id, cell_name) == expected_value


def csv_files(download_dir: Path) -> set[Path]:
    return set(download_dir.glob("*.csv"))


def wait_for_new_csv_download(
    download_dir: Path,
    previous_files: set[Path],
) -> Path:
    deadline = time.time() + 15

    while time.time() < deadline:
        if list(download_dir.glob("*.crdownload")):
            time.sleep(0.25)
            continue

        new_files = csv_files(download_dir) - previous_files

        if new_files:
            return max(new_files, key=lambda path: path.stat().st_mtime)

        time.sleep(0.25)

    raise AssertionError("Expected a new CSV file to be downloaded.")


def assert_no_new_csv_download(download_dir: Path, previous_files: set[Path]) -> None:
    deadline = time.time() + 5

    while time.time() < deadline:
        if list(download_dir.glob("*.crdownload")):
            raise AssertionError(
                "A CSV download started even though the result set is empty."
            )

        new_files = csv_files(download_dir) - previous_files

        if new_files:
            raise AssertionError(
                f"Expected no CSV download for an empty result set, got: {new_files}"
            )

        time.sleep(0.25)


def read_csv_rows(csv_path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with csv_path.open(newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)

        return reader.fieldnames or [], rows


def assert_public_csv_header(fieldnames: list[str]) -> None:
    expected_fields = {
        "id",
        "title",
        "category",
        "status",
        "created_at",
        "latitude",
        "longitude",
    }

    assert expected_fields.issubset(set(fieldnames))


class TestPublicReports:
    # UC-04 Main scenario:
    # visitor sees the public map, sees a report marker, and opens the related report detail.
    def test_uc04_browse_reports_on_map_and_open_report(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        wait_for_visible_id(wait, "public-map-card")
        wait_for_visible_id(wait, "public-map")
        wait_for_visible_id(wait, "public-report-table")
        wait_for_visible_id(wait, "public-report-table-body")

        first_row = wait_for_public_rows(wait)[0]
        row_id = first_row.get_attribute("id")
        expected_title = get_cell_text(driver, row_id, "title")

        marker_id = f"{row_id}-map-marker"

        wait.until(
            lambda current_driver: len(
                current_driver.find_elements(By.ID, marker_id)
            )
            > 0,
            message="Expected a map marker for the first public report.",
        )

        click_by_id(driver, wait, f"{row_id}-open-link")

        wait.until(EC.url_contains("/reports/"))

        wait_for_visible_id(wait, "report-detail-page")
        wait_for_visible_id(wait, "report-detail-map-card")

        assert wait_for_visible_id(wait, "report-detail-title").text.strip() == expected_title

    # UC-06 Main scenario:
    # opening a public report detail shows the selected report public information.
    def test_uc06_open_report_detail_from_public_table(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        first_row = wait_for_public_rows(wait)[0]
        row_id = first_row.get_attribute("id")

        expected_title = get_cell_text(driver, row_id, "title")
        expected_status = get_cell_text(driver, row_id, "status")
        expected_category = get_cell_text(driver, row_id, "category")

        click_by_id(driver, wait, f"{row_id}-open-link")

        wait.until(EC.url_contains("/reports/"))

        wait_for_visible_id(wait, "report-detail-page")
        wait_for_visible_id(wait, "report-detail-summary-section")

        assert wait_for_visible_id(wait, "report-detail-title").text.strip() == expected_title
        assert expected_status in wait_for_visible_id(wait, "report-detail-status").text.strip()
        assert wait_for_visible_id(wait, "report-detail-category-value").text.strip() == expected_category
        assert wait_for_visible_id(wait, "report-detail-description").text.strip() != ""

        assert wait_for_visible_id(wait, "report-detail-metadata").is_displayed()
        assert wait_for_visible_id(wait, "report-detail-map-card").is_displayed()
        assert wait_for_visible_id(wait, "report-detail-map").is_displayed()
        assert wait_for_visible_id(wait, "report-detail-photos-card").is_displayed()
        assert wait_for_visible_id(wait, "report-detail-photo-grid").is_displayed()
        assert wait_for_visible_id(wait, "status-history-card").is_displayed()
        assert wait_for_visible_id(wait, "status-history-list").is_displayed()

    # UC-06 Extension 2a:
    # unavailable report detail shows a clear error message.
    def test_uc06_unavailable_report_shows_error(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/reports/9999999")

        error_message = wait_for_visible_id(wait, "report-detail-error")

        assert error_message.is_displayed()
        assert error_message.text.strip() != ""

    # UC-05 Main scenario:
    # combined filters should update the visible table and export URL.
    def test_uc05_filter_reports_by_category_status_date_and_sort(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        first_row = wait_for_public_rows(wait)[0]
        first_row_id = first_row.get_attribute("id")

        expected_category = get_cell_text(driver, first_row_id, "category")
        expected_status = get_cell_text(driver, first_row_id, "status")

        select_option_by_visible_text(
            driver.find_element(By.ID, "public-filter-category"),
            expected_category,
        )
        select_option_by_visible_text(
            driver.find_element(By.ID, "public-filter-status"),
            expected_status,
        )

        set_datetime_value(driver, "public-filter-date-from", "2000-01-01T00:00")
        set_datetime_value(driver, "public-filter-date-to", "2999-12-31T23:59")

        Select(driver.find_element(By.ID, "public-filter-sort")).select_by_value("asc")

        click_by_id(driver, wait, "public-filter-submit")

        rows = wait_until_rows_match_filters(
            wait,
            expected_category=expected_category,
            expected_status=expected_status,
        )

        export_href = driver.find_element(By.ID, "public-export-link").get_attribute(
            "href"
        )
        export_query = parse_qs(urlparse(export_href).query)

        assert len(rows) >= 1
        assert (
            Select(
                driver.find_element(By.ID, "public-filter-sort")
            ).first_selected_option.get_attribute("value")
            == "asc"
        )

        assert "category_id" in export_query
        assert export_query.get("status") == [expected_status]
        assert export_query.get("sort") == ["asc"]
        assert export_query.get("date_from", [""])[0].startswith("2000-01-01")
        assert export_query.get("date_to", [""])[0].startswith("2999-12-31")

    # UC-05 Main scenario:
    # after applying a status filter, the visible table should contain only matching rows
    # or become empty.
    def test_uc05_filter_reports_by_status_updates_visible_rows(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        first_row = wait_for_public_rows(wait)[0]
        first_row_id = first_row.get_attribute("id")
        original_status = get_cell_text(driver, first_row_id, "status")

        selected_status = select_first_different_option(
            driver.find_element(By.ID, "public-filter-status"),
            original_status,
        )

        click_by_id(driver, wait, "public-filter-submit")

        wait_until_rows_match_single_filter(
            wait,
            cell_name="status",
            expected_value=selected_status,
        )

        assert_rows_match_single_filter(
            driver,
            cell_name="status",
            expected_value=selected_status,
        )

    # UC-05 Main scenario:
    # after applying a category filter, the visible table should contain only matching rows
    # or become empty.
    def test_uc05_filter_reports_by_category_updates_visible_rows(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        first_row = wait_for_public_rows(wait)[0]
        first_row_id = first_row.get_attribute("id")
        original_category = get_cell_text(driver, first_row_id, "category")

        selected_category = select_first_different_option(
            driver.find_element(By.ID, "public-filter-category"),
            original_category,
        )

        click_by_id(driver, wait, "public-filter-submit")

        wait_until_rows_match_single_filter(
            wait,
            cell_name="category",
            expected_value=selected_category,
        )

        assert_rows_match_single_filter(
            driver,
            cell_name="category",
            expected_value=selected_category,
        )

    # UC-05 Extension 4a / documented BUG-UC05-01:
    # no-match filters should clear the visible public view and avoid stale/global stats.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC05-01: after applying no-match filters, the public table is empty "
            "but public-total-reports-value remains stale/global instead of becoming 0."
        )
    )
    def test_uc05_no_matching_filters_should_clear_public_view(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        wait_for_public_rows(wait)

        set_datetime_value(driver, "public-filter-date-from", "2999-01-01T00:00")
        set_datetime_value(driver, "public-filter-date-to", "2999-12-31T23:59")

        click_by_id(driver, wait, "public-filter-submit")

        wait.until(
            lambda current_driver: len(public_report_rows(current_driver)) == 0,
            message="Expected no public rows for a future date range.",
        )

        total_reports = wait_for_visible_id(wait, "public-total-reports-value")

        assert total_reports.text.strip() == "0"

    # UC-08 Main scenario:
    # exporting the visible public report list downloads a CSV with public fields.
    def test_uc08_export_visible_reports_csv(
        self,
        driver,
        base_url,
        wait,
        download_dir,
    ):
        driver.get(f"{base_url}/")

        wait_for_public_rows(wait)

        previous_files = csv_files(download_dir)

        click_by_id(driver, wait, "public-export-link")

        csv_path = wait_for_new_csv_download(download_dir, previous_files)
        fieldnames, rows = read_csv_rows(csv_path)

        assert_public_csv_header(fieldnames)
        assert len(rows) >= 1

    # UC-08 Extension 2a / documented BUG-UC08-01:
    # empty result set should not generate a misleading empty CSV.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC08-01: when the filtered result set is empty, the application "
            "downloads a header-only CSV instead of informing the visitor that "
            "there are no reports to export."
        )
    )
    def test_uc08_empty_result_export_should_not_create_csv(
        self,
        driver,
        base_url,
        wait,
        download_dir,
    ):
        driver.get(f"{base_url}/")

        wait_for_visible_id(wait, "public-filter-form")

        set_datetime_value(driver, "public-filter-date-from", "2999-01-01T00:00")
        set_datetime_value(driver, "public-filter-date-to", "2999-12-31T23:59")

        click_by_id(driver, wait, "public-filter-submit")

        wait.until(
            lambda current_driver: len(public_report_rows(current_driver)) == 0,
            message="Expected no rows before exporting an empty filtered result.",
        )

        previous_files = csv_files(download_dir)

        click_by_id(driver, wait, "public-export-link")

        assert_no_new_csv_download(download_dir, previous_files)

    # UC-09 Main scenario:
    # public statistics are visible.
    def test_uc09_view_public_statistics(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        total_reports = wait_for_visible_id(wait, "public-total-reports-value")
        category_stats = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, PUBLIC_CATEGORY_STAT_XPATH))
        )
        trend_stats = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, PUBLIC_TREND_STAT_XPATH))
        )

        assert total_reports.text.strip() != ""
        assert len(category_stats) > 0
        assert len(trend_stats) > 0

    # UC-09 Main scenario / documented BUG-UC09-02:
    # changing trend granularity can intermittently clear trend statistics.
    @pytest.mark.implementation_bug(
        reason=(
            "BUG-UC09-02: after changing public trend granularity, the trend "
            "statistics can intermittently become empty even though public reports exist."
        )
    )
    def test_uc09_trend_granularity_should_keep_trend_statistics(
        self,
        driver,
        base_url,
        wait,
    ):
        driver.get(f"{base_url}/")

        wait_for_visible_id(wait, "public-total-reports-value")

        initial_trends = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, PUBLIC_TREND_STAT_XPATH))
        )

        assert len(initial_trends) > 0

        Select(driver.find_element(By.ID, "public-stat-granularity")).select_by_value(
            "month"
        )

        month_trends = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, PUBLIC_TREND_STAT_XPATH))
        )

        assert len(month_trends) > 0