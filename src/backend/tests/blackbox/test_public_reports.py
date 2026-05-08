from __future__ import annotations

from datetime import datetime

import pytest

from participium.models.enums import ReportStatus
from participium.models.report import Report
from participium.services.report_service import ReportService


# =========================================================
# FAKE INFRASTRUCTURE
# =========================================================

class FakeSession:
    def commit(self):
        pass

    def flush(self):
        pass


class FakeStorageService:
    def save(self, file):
        return "fake_path"


class FakeNotificationService:
    def notify_status_change(self, recipients, report, body):
        pass


class FakeCategory:
    def __init__(self, id, name):
        self.id = id
        self.name = name
        self.is_active = True


class FakeReportRepository:
    def __init__(self):
        self.reports = []

    def list_reports(
        self,
        public_only=True,
        category_id=None,
        status=None,
        date_from=None,
        date_to=None,
        sort="desc",
    ):
        results = self.reports

        # filtro categoria
        if category_id is not None:
            results = [
                r for r in results
                if r.category_id == category_id
            ]

        # filtro stato
        if status is not None:
            results = [
                r for r in results
                if r.status == status
            ]

        # filtro date
        if date_from is not None:
            results = [
                r for r in results
                if r.created_at >= date_from
            ]

        if date_to is not None:
            results = [
                r for r in results
                if r.created_at <= date_to
            ]

        # ordinamento
        reverse = sort == "desc"

        results = sorted(
            results,
            key=lambda r: r.created_at,
            reverse=reverse,
        )

        return results


# =========================================================
# FIXTURE
# =========================================================

@pytest.fixture
def report_service():

    repo = FakeReportRepository()

    def make_report(
        id,
        category_id,
        status,
        created_at,
    ):
        r = Report(
            id=id,
            title=f"Report {id}",
            description="test",
            latitude=45.0,
            longitude=7.0,
            is_anonymous=False,
            status=status,
            reporter_id=1,
            category_id=category_id,
        )

        r.created_at = created_at
        r.category = FakeCategory(category_id, f"Category {category_id}")

        return r

    repo.reports = [
        make_report(
            1,
            1,
            ReportStatus.ASSIGNED,
            datetime(2026, 1, 10),
        ),
        make_report(
            2,
            1,
            ReportStatus.RESOLVED,
            datetime(2026, 1, 20),
        ),
        make_report(
            3,
            2,
            ReportStatus.ASSIGNED,
            datetime(2026, 2, 10),
        ),
    ]

    service = ReportService(
        session=FakeSession(),
        report_repository=repo,
        category_repository=None,
        storage_service=FakeStorageService(),
        notification_service=FakeNotificationService(),
    )

    return service


# =========================================================
# TC6-1
# EC1 × EC5 × EC9 × EC10
# =========================================================

def test_TC6_1_no_filters_default_sort(report_service):

    reports = report_service.list_public_reports()

    assert len(reports) == 3

    # default desc
    assert reports[0].id == 3
    assert reports[1].id == 2
    assert reports[2].id == 1


# =========================================================
# TC6-2
# EC2 × EC5 × EC8 × EC10
# =========================================================

def test_TC6_2_category_filter(report_service):

    reports = report_service.list_public_reports(
        category_id=1,
        sort="desc",
    )

    assert len(reports) == 2

    for r in reports:
        assert r.category_id == 1


# =========================================================
# TC6-3
# EC3 × EC5 × EC8 × EC10
# =========================================================

def test_TC6_3_status_filter(report_service):

    reports = report_service.list_public_reports(
        status=ReportStatus.ASSIGNED,
        sort="desc",
    )

    assert len(reports) == 2

    for r in reports:
        assert r.status == ReportStatus.ASSIGNED


# =========================================================
# TC6-4
# EC4 × EC6 × EC7 × EC10
# =========================================================

def test_TC6_4_combined_filters(report_service):

    reports = report_service.list_public_reports(
        category_id=1,
        status=ReportStatus.ASSIGNED,
        date_from=datetime(2026, 1, 1),
        date_to=datetime(2026, 1, 31),
        sort="asc",
    )

    assert len(reports) == 1

    assert reports[0].id == 1
    assert reports[0].category_id == 1
    assert reports[0].status == ReportStatus.ASSIGNED


# =========================================================
# TC6-5
# EC4 × EC5 × EC8 × EC11
# =========================================================

def test_TC6_5_no_match(report_service):

    reports = report_service.list_public_reports(
        category_id=999,
        status=ReportStatus.RESOLVED,
        sort="desc",
    )

    assert reports == []

# =========================================================
# REPORT ID BOUNDARY
# =========================================================

# ---------------------------------------------------------
# TCB6-1
# Limite date: date_from uguale a date_to (stesso istante)
# ---------------------------------------------------------

def test_TCB6_1_boundary_exact_date_match(report_service):
    # La data esatta del report ID 2 è datetime(2026, 1, 20)
    reports = report_service.list_public_reports(
        date_from=datetime(2026, 1, 20),
        date_to=datetime(2026, 1, 20),
    )
    assert len(reports) == 1
    assert reports[0].id == 2



# ---------------------------------------------------------
# TCB6-2
# Limite sort: stringa non valida (verifica che non esploda e applichi un fallback)
# ---------------------------------------------------------
def test_TCB6_2_boundary_invalid_sort(report_service):
    # Siccome il codice fa `reverse = sort == "desc"`, qualsiasi altra 
    # stringa (es. "pippo") farà `reverse=False`, comportandosi come "asc"
    reports = report_service.list_public_reports(sort="pippo")
    
    assert len(reports) == 3
    # Ordine crescente (asc): ID 1, 2, 3
    assert reports[0].id == 1