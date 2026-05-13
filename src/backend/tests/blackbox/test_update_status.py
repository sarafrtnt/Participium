from __future__ import annotations

import pytest

from participium.core.exceptions import (
    AuthorizationError,
    NotFoundError,
    ValidationError,
)
from participium.models.enums import ReportStatus, Role
from participium.models.report import Report
from participium.models.user import User
from participium.services.report_service import ReportService


# Fake Infrastructure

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


class FakeCategoryRepository:
    def get_by_id(self, category_id):
        if category_id == 1:
            return FakeCategory(1, "Public Lighting")

        if category_id == 2:
            return FakeCategory(2, "Roads")

        return None


class FakeReportRepository:
    def __init__(self):
        self.reports = {}
        self.status_entries = []

    def get_by_id(self, report_id):
        return self.reports.get(report_id)

    def add_status_entry(self, entry):
        self.status_entries.append(entry)


# Users

ADMIN = User(
    id=1,
    username="admin",
    first_name="Admin",
    last_name="System",
    email="admin@test.com",
    password_hash="hash",
    role=Role.ADMIN,
    is_active=True,
    is_email_verified=True,
)

OPERATOR = User(
    id=2,
    username="operator",
    first_name="Mario",
    last_name="Rossi",
    email="op@test.com",
    password_hash="hash",
    role=Role.OPERATOR,
    category_id=1,
    is_active=True,
    is_email_verified=True,
)

OPERATOR_WRONG_CATEGORY = User(
    id=3,
    username="operator2",
    first_name="Luigi",
    last_name="Verdi",
    email="op2@test.com",
    password_hash="hash",
    role=Role.OPERATOR,
    category_id=2,
    is_active=True,
    is_email_verified=True,
)

CITIZEN = User(
    id=4,
    username="citizen",
    first_name="Anna",
    last_name="Bianchi",
    email="cit@test.com",
    password_hash="hash",
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=True,
)


# Fixture

@pytest.fixture
def report_service():
    repo = FakeReportRepository()

    def make_report(report_id, status):
        report = Report(
            id=report_id,
            title="test",
            description="test",
            latitude=45.0,
            longitude=7.0,
            is_anonymous=False,
            status=status,
            rejection_reason=None,
            reporter_id=10,
            category_id=1,
        )

        report.category = FakeCategory(1, "Public Lighting")
        report.reporter = CITIZEN
        report.followers = []

        return report

    repo.reports[101] = make_report(
        101,
        ReportStatus.PENDING_APPROVAL,
    )

    repo.reports[102] = make_report(
        102,
        ReportStatus.RESOLVED,
    )

    repo.reports[1] = make_report(
        1,
        ReportStatus.PENDING_APPROVAL,
    )

    return ReportService(
        session=FakeSession(),
        report_repository=repo,
        category_repository=FakeCategoryRepository(),
        storage_service=FakeStorageService(),
        notification_service=FakeNotificationService(),
    )


# Equivalence Class Tests

# TC5-01
def test_TC5_01_admin_assignment(report_service):
    result = report_service.update_status(
        report_id=101,
        operator=ADMIN,
        next_status_value=ReportStatus.ASSIGNED.value,
        note="In carico",
    )

    assert isinstance(result, Report)
    assert result.status == ReportStatus.ASSIGNED
    assert result.rejection_reason is None


# TC5-02
def test_TC5_02_success_rejection(report_service):
    result = report_service.update_status(
        report_id=101,
        operator=OPERATOR,
        next_status_value=ReportStatus.REJECTED.value,
        note="Documentazione insufficiente",
    )

    assert isinstance(result, Report)
    assert result.status == ReportStatus.REJECTED
    assert result.rejection_reason == "Documentazione insufficiente"


# TC5-03
def test_TC5_03_rejection_no_note(report_service):
    with pytest.raises(ValidationError):
        report_service.update_status(
            report_id=101,
            operator=OPERATOR,
            next_status_value=ReportStatus.REJECTED.value,
            note=None,
        )


# TC5-04
def test_TC5_04_transition_denied(report_service):
    with pytest.raises(ValidationError):
        report_service.update_status(
            report_id=102,
            operator=OPERATOR,
            next_status_value=ReportStatus.ASSIGNED.value,
            note="Reset",
        )


# TC5-05
def test_TC5_05_citizen_unauthorized(report_service):
    with pytest.raises(AuthorizationError):
        report_service.update_status(
            report_id=101,
            operator=CITIZEN,
            next_status_value=ReportStatus.ASSIGNED.value,
            note="Errore",
        )


# TC5-06
def test_TC5_06_report_not_found(report_service):
    with pytest.raises(NotFoundError):
        report_service.update_status(
            report_id=999,
            operator=OPERATOR,
            next_status_value=ReportStatus.ASSIGNED.value,
            note="Test",
        )


# TC5-07
def test_TC5_07_wrong_category(report_service):
    with pytest.raises(AuthorizationError):
        report_service.update_status(
            report_id=101,
            operator=OPERATOR_WRONG_CATEGORY,
            next_status_value=ReportStatus.ASSIGNED.value,
            note="Test",
        )


# TC5-08
def test_TC5_08_invalid_status_value(report_service):
    with pytest.raises(ValidationError):
        report_service.update_status(
            report_id=101,
            operator=OPERATOR,
            next_status_value="pippo_stato_inventato",
            note="Test",
        )


# Boundary / Additional cases

# TCB5-01
def test_TCB5_01_operator_authorized(report_service):
    result = report_service.update_status(
        report_id=101,
        operator=OPERATOR,
        next_status_value=ReportStatus.ASSIGNED.value,
        note=None,
    )

    assert isinstance(result, Report)
    assert result.status == ReportStatus.ASSIGNED


# TCB5-02
def test_TCB5_02_admin_authorized(report_service):
    result = report_service.update_status(
        report_id=101,
        operator=ADMIN,
        next_status_value=ReportStatus.ASSIGNED.value,
        note=None,
    )

    assert isinstance(result, Report)
    assert result.status == ReportStatus.ASSIGNED


# TCB5-03
def test_TCB5_03_citizen_forbidden(report_service):
    with pytest.raises(AuthorizationError):
        report_service.update_status(
            report_id=101,
            operator=CITIZEN,
            next_status_value=ReportStatus.ASSIGNED.value,
            note=None,
        )


# TCB5-04
def test_TCB5_04_note_min_valid(report_service):
    result = report_service.update_status(
        report_id=101,
        operator=OPERATOR,
        next_status_value=ReportStatus.REJECTED.value,
        note="A",
    )

    assert isinstance(result, Report)
    assert result.status == ReportStatus.REJECTED
    assert result.rejection_reason == "A"


# TCB5-05
def test_TCB5_05_note_empty(report_service):
    with pytest.raises(ValidationError):
        report_service.update_status(
            report_id=101,
            operator=OPERATOR,
            next_status_value=ReportStatus.REJECTED.value,
            note="",
        )


# TCB5-06
def test_TCB5_06_report_id_min(report_service):
    result = report_service.update_status(
        report_id=1,
        operator=OPERATOR,
        next_status_value=ReportStatus.ASSIGNED.value,
        note=None,
    )

    assert isinstance(result, Report)
    assert result.status == ReportStatus.ASSIGNED


# TCB5-07
def test_TCB5_07_report_id_zero(report_service):
    with pytest.raises(NotFoundError):
        report_service.update_status(
            report_id=0,
            operator=OPERATOR,
            next_status_value=ReportStatus.ASSIGNED.value,
            note=None,
        )