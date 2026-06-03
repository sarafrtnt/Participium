from __future__ import annotations

from datetime import datetime

import pytest

from participium.models.enums import ReportStatus
from participium.models.report import Report
from participium.services.report_service import ReportService


# Fake Infrastructure

class FakeReportRepository:
    def __init__(self, reports):
        self.reports = reports
        self.last_call = None

    def list_reports(
        self,
        public_only=True,
        category_id=None,
        status=None,
        date_from=None,
        date_to=None,
        sort="desc",
    ):
        self.last_call = {
            "public_only": public_only,
            "category_id": category_id,
            "status": status,
            "date_from": date_from,
            "date_to": date_to,
            "sort": sort,
        }

        return self.reports


class FakeSession:
    pass


@pytest.fixture
def sample_reports():
    return [
        Report(
            id=1,
            title="Report 1",
            description="test",
            latitude=45.0,
            longitude=7.0,
            is_anonymous=False,
            status=ReportStatus.ASSIGNED,
            reporter_id=1,
            category_id=1,
        )
    ]


@pytest.fixture
def report_service(sample_reports):
    repo = FakeReportRepository(sample_reports)

    service = ReportService(
        session=FakeSession(),
        report_repository=repo,
        category_repository=None,
        storage_service=None,
        notification_service=None,
    )

    service.fake_repo = repo

    return service


# Tests

# TC6-01
def test_TC6_01_no_filters_default_sort(report_service, sample_reports):
    reports = report_service.list_public_reports()

    assert reports == sample_reports
    assert report_service.fake_repo.last_call == {
        "public_only": True,
        "category_id": None,
        "status": None,
        "date_from": None,
        "date_to": None,
        "sort": "desc",
    }


# TC6-02
def test_TC6_02_category_filter(report_service, sample_reports):
    reports = report_service.list_public_reports(
        category_id=1,
        sort="desc",
    )

    assert reports == sample_reports
    assert report_service.fake_repo.last_call["public_only"] is True
    assert report_service.fake_repo.last_call["category_id"] == 1
    assert report_service.fake_repo.last_call["status"] is None
    assert report_service.fake_repo.last_call["date_from"] is None
    assert report_service.fake_repo.last_call["date_to"] is None
    assert report_service.fake_repo.last_call["sort"] == "desc"


# TC6-03
def test_TC6_03_status_filter(report_service, sample_reports):
    reports = report_service.list_public_reports(
        status=ReportStatus.ASSIGNED,
        sort="desc",
    )

    assert reports == sample_reports
    assert report_service.fake_repo.last_call["public_only"] is True
    assert report_service.fake_repo.last_call["category_id"] is None
    assert report_service.fake_repo.last_call["status"] == ReportStatus.ASSIGNED
    assert report_service.fake_repo.last_call["date_from"] is None
    assert report_service.fake_repo.last_call["date_to"] is None
    assert report_service.fake_repo.last_call["sort"] == "desc"


# TC6-04
def test_TC6_04_combined_filters(report_service, sample_reports):
    date_from = datetime(2026, 1, 1)
    date_to = datetime(2026, 1, 31)

    reports = report_service.list_public_reports(
        category_id=1,
        status=ReportStatus.ASSIGNED,
        date_from=date_from,
        date_to=date_to,
        sort="asc",
    )

    assert reports == sample_reports
    assert report_service.fake_repo.last_call == {
        "public_only": True,
        "category_id": 1,
        "status": ReportStatus.ASSIGNED,
        "date_from": date_from,
        "date_to": date_to,
        "sort": "asc",
    }


# TC6-05
def test_TC6_05_no_match():
    repo = FakeReportRepository([])

    service = ReportService(
        session=FakeSession(),
        report_repository=repo,
        category_repository=None,
        storage_service=None,
        notification_service=None,
    )

    reports = service.list_public_reports(
        category_id=999,
        status=ReportStatus.RESOLVED,
        sort="desc",
    )

    assert reports == []
    assert repo.last_call == {
        "public_only": True,
        "category_id": 999,
        "status": ReportStatus.RESOLVED,
        "date_from": None,
        "date_to": None,
        "sort": "desc",
    }


# Boundary Value Analysis

# TCB6-01
def test_TCB6_01_date_from_equals_date_to(report_service, sample_reports):
    date_value = datetime(2026, 1, 20)

    reports = report_service.list_public_reports(
        date_from=date_value,
        date_to=date_value,
        sort="desc",
    )

    assert reports == sample_reports
    assert report_service.fake_repo.last_call == {
        "public_only": True,
        "category_id": None,
        "status": None,
        "date_from": date_value,
        "date_to": date_value,
        "sort": "desc",
    }