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


# =========================================================
# USERS
# =========================================================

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


# =========================================================
# FIXTURE
# =========================================================

@pytest.fixture
def report_service():

    repo = FakeReportRepository()

    def make_report(report_id, status):

        r = Report(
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

        r.category = FakeCategory(1, "Public Lighting")
        r.reporter = CITIZEN
        r.followers = []

        return r

    # valid transition fixture
    repo.reports[101] = make_report(
        101,
        ReportStatus.PENDING_APPROVAL,
    )

    # invalid transition fixture
    repo.reports[102] = make_report(
        102,
        ReportStatus.RESOLVED,
    )

    # minimum valid id fixture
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


# =========================================================
# EQUIVALENCE CLASS TESTS
# =========================================================

# ---------------------------------------------------------
# TC5-1
# authorized operator/admin
# ---------------------------------------------------------

def test_TC5_1_admin_assignment(report_service):

    result = report_service.update_status(
        101,
        ADMIN,
        ReportStatus.ASSIGNED.value,
        "In carico",
    )

    assert result.status == ReportStatus.ASSIGNED


# ---------------------------------------------------------
# TC5-2
# rejected with valid note
# ---------------------------------------------------------

def test_TC5_2_success_rejection(report_service):

    result = report_service.update_status(
        101,
        OPERATOR,
        ReportStatus.REJECTED.value,
        "Documentazione insufficiente",
    )

    assert result.status == ReportStatus.REJECTED
    assert result.rejection_reason == "Documentazione insufficiente"


# ---------------------------------------------------------
# TC5-3
# rejected without note
# ---------------------------------------------------------

def test_TC5_3_rejection_no_note(report_service):

    with pytest.raises(ValidationError):

        report_service.update_status(
            101,
            OPERATOR,
            ReportStatus.REJECTED.value,
            None,
        )


# ---------------------------------------------------------
# TC5-4
# invalid transition
# ---------------------------------------------------------

def test_TC5_4_transition_denied(report_service):

    with pytest.raises(ValidationError):

        report_service.update_status(
            102,
            OPERATOR,
            ReportStatus.ASSIGNED.value,
            "Reset",
        )


# ---------------------------------------------------------
# TC5-5
# unauthorized citizen
# ---------------------------------------------------------

def test_TC5_5_citizen_unauthorized(report_service):

    with pytest.raises(AuthorizationError):

        report_service.update_status(
            101,
            CITIZEN,
            ReportStatus.ASSIGNED.value,
            "Errore",
        )


# ---------------------------------------------------------
# TC5-6
# report not found
# ---------------------------------------------------------

def test_TC5_6_report_not_found(report_service):

    with pytest.raises(NotFoundError):

        report_service.update_status(
            999,
            OPERATOR,
            ReportStatus.ASSIGNED.value,
            "Test",
        )


# ---------------------------------------------------------
# TC5-7
# category mismatch
# ---------------------------------------------------------

def test_TC5_7_wrong_category(report_service):

    with pytest.raises(AuthorizationError):

        report_service.update_status(
            101,
            OPERATOR_WRONG_CATEGORY,
            ReportStatus.ASSIGNED.value,
            "Test",
        )


# ---------------------------------------------------------
# TC5-8
# invalid status value (not in Enum)
# ---------------------------------------------------------

def test_TC5_8_invalid_status_value(report_service):

    with pytest.raises(ValidationError, match="Invalid report status."):

        report_service.update_status(
            101, 
            OPERATOR, 
            "pippo_stato_inventato", 
            "Test"
        )


# =========================================================
# BOUNDARY VALUE ANALYSIS
# =========================================================

# ---------------------------------------------------------
# TCB5-1
# minimum authorized role
# ---------------------------------------------------------

def test_TCB5_1_operator_authorized(report_service):

    result = report_service.update_status(
        101,
        OPERATOR,
        ReportStatus.ASSIGNED.value,
        None,
    )

    assert result.status == ReportStatus.ASSIGNED


# ---------------------------------------------------------
# TCB5-2
# maximum privilege role
# ---------------------------------------------------------

def test_TCB5_2_admin_authorized(report_service):

    result = report_service.update_status(
        101,
        ADMIN,
        ReportStatus.ASSIGNED.value,
        None,
    )

    assert result.status == ReportStatus.ASSIGNED


# ---------------------------------------------------------
# TCB5-3
# unauthorized role
# ---------------------------------------------------------

def test_TCB5_3_citizen_forbidden(report_service):

    with pytest.raises(AuthorizationError):

        report_service.update_status(
            101,
            CITIZEN,
            ReportStatus.ASSIGNED.value,
            None,
        )


# ---------------------------------------------------------
# TCB5-4
# minimum valid note length
# ---------------------------------------------------------

def test_TCB5_4_note_min_valid(report_service):

    result = report_service.update_status(
        101,
        OPERATOR,
        ReportStatus.REJECTED.value,
        "A",
    )

    assert result.rejection_reason == "A"


# ---------------------------------------------------------
# TCB5-5
# empty note
# ---------------------------------------------------------

def test_TCB5_5_note_empty(report_service):

    with pytest.raises(ValidationError):

        report_service.update_status(
            101,
            OPERATOR,
            ReportStatus.REJECTED.value,
            "",
        )


# ---------------------------------------------------------
# TCB5-6
# whitespace note
# ---------------------------------------------------------

def test_TCB5_6_note_whitespace(report_service):

    result = report_service.update_status(
        101,
        OPERATOR,
        ReportStatus.REJECTED.value,
        " ",
    )

    assert result.status == ReportStatus.REJECTED
    assert result.rejection_reason == " "


# =========================================================
# REPORT ID BOUNDARY
# =========================================================

# ---------------------------------------------------------
# TCB5-7
# minimum valid id
# ---------------------------------------------------------

def test_TCB5_7_report_id_min(report_service):

    result = report_service.update_status(
        1,
        OPERATOR,
        ReportStatus.ASSIGNED.value,
        None,
    )

    assert result.status == ReportStatus.ASSIGNED


# ---------------------------------------------------------
# TCB5-8
# invalid id below boundary
# ---------------------------------------------------------

def test_TCB5_8_report_id_zero(report_service):

    with pytest.raises(NotFoundError):

        report_service.update_status(
            0,
            OPERATOR,
            ReportStatus.ASSIGNED.value,
            None,
        )