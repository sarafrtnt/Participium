from __future__ import annotations

from datetime import datetime
from unittest.mock import Mock, ANY, call, patch

import pytest

from participium.models.enums import ReportStatus, Role
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.core.exceptions import AuthorizationError, NotFoundError, ValidationError
from participium.services.report_service import ReportService


pytestmark = pytest.mark.whitebox


# --- HELPERS ---

def _user(*, user_id: int, role: Role = Role.CITIZEN, category_id: int | None = None) -> Mock:
    user = Mock()
    user.id = user_id
    user.role = role
    user.category_id = category_id
    return user

def _category(*, category_id: int, is_active: bool = True) -> Mock:
    category = Mock()
    category.id = category_id
    category.is_active = is_active
    category.name = f"Categoria {category_id}"
    return category

def _report(
    *, 
    report_id: int = 1, 
    status: ReportStatus = ReportStatus.PENDING_APPROVAL, 
    reporter_id: int = 10, 
    category_id: int = 5
) -> Mock:
    report = Mock()
    report.id = report_id
    report.status = status
    report.reporter_id = reporter_id
    report.category_id = category_id
    report.category = _category(category_id=category_id)
    report.title = "Titolo del report"
    report.created_at = datetime(2024, 1, 1, 12, 0, 0)
    report.latitude = 45.0
    report.longitude = 9.0
    report.reporter = _user(user_id=reporter_id)
    report.followers = []
    return report

# --- FIXTURES ---

@pytest.fixture
def report_service_bundle() -> dict[str, object]:
    session = Mock()
    category_repository = Mock()
    report_repository = Mock()
    storage_service = Mock()
    notification_service = Mock()
    
    service = ReportService(
        session=session,
        category_repository=category_repository,
        report_repository=report_repository,
        storage_service=storage_service,
        notification_service=notification_service,
    )

    return {
        "service": service,
        "session": session,
        "category_repository": category_repository,
        "report_repository": report_repository,
        "storage_service": storage_service,
        "notification_service": notification_service,
    }


# ==============================================================================
# TEST: list_public_reports, list_user_reports, list_pending_reports
# ==============================================================================

def test_list_public_reports_delegates_to_repository(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    repo.list_reports.return_value = ["report1", "report2"]

    dt = datetime.now()
    result = service.list_public_reports(category_id=1, status=ReportStatus.IN_PROGRESS, date_from=dt, sort="asc")

    repo.list_reports.assert_called_once_with(
        public_only=True,
        category_id=1,
        status=ReportStatus.IN_PROGRESS,
        date_from=dt,
        date_to=None,
        sort="asc",
    )
    assert result == ["report1", "report2"]

def test_list_public_reports_defaults(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    
    service.list_public_reports()

    repo.list_reports.assert_called_once_with(
        public_only=True,
        category_id=None,
        status=None,
        date_from=None,
        date_to=None,
        sort="desc",
    )

def test_list_user_reports_delegates_to_repository(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    user = _user(user_id=42)
    
    service.list_user_reports(user)
    repo.list_user_reports.assert_called_once_with(42)

def test_list_pending_reports_unpacks_filters(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    
    dt_from, dt_to = datetime(2024, 1, 1), datetime(2024, 1, 31)
    filters = {"category_id": 5, "date_from": dt_from, "date_to": dt_to, "extra_ignored": True}
    
    service.list_pending_reports(filters)
    repo.list_pending.assert_called_once_with(category_id=5, date_from=dt_from, date_to=dt_to)

def test_list_operator_reports_delegates_to_repository(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    operator = _user(user_id=1, role=Role.OPERATOR, category_id=5)
    
    service.list_operator_reports(operator)
    repo.list_operator_reports.assert_called_once_with(Role.OPERATOR, 5)


# ==============================================================================
# TEST: get_report & get_accessible_report
# ==============================================================================

def test_get_report_raises_not_found(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    report_service_bundle["report_repository"].get_by_id.return_value = None

    with pytest.raises(NotFoundError, match="Report not found."):
        service.get_report(999)

def test_get_report_success(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    expected_report = _report(report_id=1)
    report_service_bundle["report_repository"].get_by_id.return_value = expected_report

    assert service.get_report(1) == expected_report

def test_get_accessible_report_returns_if_public(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    mock_report = _report()
    service.get_report = Mock(return_value=mock_report)
    service.is_public = Mock(return_value=True)

    assert service.get_accessible_report(1) == mock_report

def test_get_accessible_report_raises_if_private_and_no_user(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    service.get_report = Mock(return_value=_report())
    service.is_public = Mock(return_value=False)

    with pytest.raises(AuthorizationError, match="You do not have access to this report."):
        service.get_accessible_report(1, user=None)

@pytest.mark.parametrize(
    "user_override, report_override",
    [
        ({"user_id": 10, "role": Role.CITIZEN}, {"reporter_id": 10, "category_id": 5}),
        ({"user_id": 99, "role": Role.ADMIN}, {"reporter_id": 10, "category_id": 5}),
        ({"user_id": 50, "role": Role.OPERATOR, "category_id": 5}, {"reporter_id": 10, "category_id": 5}),
    ]
)
def test_get_accessible_report_allows_authorized_users(
    report_service_bundle: dict[str, object], user_override: dict, report_override: dict
) -> None:
    service = report_service_bundle["service"]
    mock_report = _report(**report_override)
    user = _user(**user_override)
    
    service.get_report = Mock(return_value=mock_report)
    service.is_public = Mock(return_value=False)

    assert service.get_accessible_report(1, user=user) == mock_report

def test_get_accessible_report_denies_wrong_operator(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    service.get_report = Mock(return_value=_report(category_id=5))
    service.is_public = Mock(return_value=False)
    
    wrong_operator = _user(user_id=50, role=Role.OPERATOR, category_id=8)

    with pytest.raises(AuthorizationError, match="You do not have access to this report."):
        service.get_accessible_report(1, user=wrong_operator)


# ==============================================================================
# TEST: follow_report & unfollow_report
# ==============================================================================

def test_follow_report_fails_if_not_public(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    service.get_report = Mock(return_value=_report())
    service.is_public = Mock(return_value=False)

    with pytest.raises(ValidationError, match="Only published reports can be followed."):
        service.follow_report(1, _user(user_id=10))

def test_follow_report_skips_if_already_following(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    session = report_service_bundle["session"]
    
    service.get_report = Mock(return_value=_report(report_id=1))
    service.is_public = Mock(return_value=True)
    repo.get_follower.return_value = Mock()

    service.follow_report(1, _user(user_id=10))

    repo.add_follower.assert_not_called()
    session.commit.assert_not_called()

def test_follow_report_adds_new_follower(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    session = report_service_bundle["session"]
    
    service.get_report = Mock(return_value=_report(report_id=1))
    service.is_public = Mock(return_value=True)
    repo.get_follower.return_value = None

    service.follow_report(1, _user(user_id=10))

    repo.add_follower.assert_called_once()
    session.commit.assert_called_once()

def test_unfollow_report_removes_follower(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    session = report_service_bundle["session"]
    
    service.get_report = Mock(return_value=_report(report_id=1))
    mock_follower = Mock()
    repo.get_follower.return_value = mock_follower

    service.unfollow_report(1, _user(user_id=10))

    repo.remove_follower.assert_called_once_with(mock_follower)
    session.commit.assert_called_once()

def test_unfollow_report_skips_if_not_following(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    session = report_service_bundle["session"]
    
    service.get_report = Mock(return_value=_report(report_id=1))
    repo.get_follower.return_value = None # Utente non segue

    service.unfollow_report(1, _user(user_id=10))

    repo.remove_follower.assert_not_called()
    session.commit.assert_not_called()


# ==============================================================================
# TEST: assign_report
# ==============================================================================

def test_assign_report_fails_for_citizens(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    citizen = _user(user_id=10, role=Role.CITIZEN)

    with pytest.raises(AuthorizationError, match="Only operators or admins can assign reports."):
        service.assign_report(1, citizen)

def test_assign_report_fails_if_wrong_category(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    operator = _user(user_id=10, role=Role.OPERATOR, category_id=9)
    service.get_report = Mock(return_value=_report(category_id=5))

    with pytest.raises(AuthorizationError, match="This report does not belong to your category."):
        service.assign_report(1, operator)

def test_assign_report_fails_if_not_pending(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    operator = _user(user_id=10, role=Role.OPERATOR, category_id=5)
    
    report = _report(category_id=5, status=ReportStatus.ASSIGNED)
    service.get_report = Mock(return_value=report)

    with pytest.raises(ValidationError, match="Only pending reports can be assigned."):
        service.assign_report(1, operator)

def test_assign_report_success(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    session = report_service_bundle["session"]
    notif = report_service_bundle["notification_service"]
    
    operator = _user(user_id=10, role=Role.OPERATOR, category_id=5)
    report = _report(report_id=1, category_id=5, status=ReportStatus.PENDING_APPROVAL)
    
    service.get_report = Mock(return_value=report)
    service._recipients = Mock(return_value=["mocked_user"])

    result = service.assign_report(1, operator)

    assert result.status == ReportStatus.ASSIGNED
    repo.add_status_entry.assert_called_once_with(ANY)
    notif.notify_status_change.assert_called_once_with(
        recipients=["mocked_user"], report=report, body=ANY
    )
    session.commit.assert_called_once()


# ==============================================================================
# TEST: update_status
# ==============================================================================

def test_update_status_fails_for_citizens(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    citizen = _user(user_id=10, role=Role.CITIZEN)

    with pytest.raises(AuthorizationError, match="Only operators and admins can update report status."):
        service.update_status(1, citizen, next_status_value="in_progress")

def test_update_status_fails_for_invalid_status(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    admin = _user(user_id=10, role=Role.ADMIN)
    service.get_report = Mock(return_value=_report())

    with pytest.raises(ValidationError, match="Invalid report status."):
        service.update_status(1, admin, next_status_value="stato_inventato")

def test_update_status_fails_if_rejection_lacks_note(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    admin = _user(user_id=10, role=Role.ADMIN)
    service.get_report = Mock(return_value=_report())

    with pytest.raises(ValidationError, match="Rejection reason is required."):
        service.update_status(1, admin, next_status_value=ReportStatus.REJECTED.value, note=None)

@patch("participium.services.report_service.ensure_transition_allowed")
def test_update_status_success(mock_ensure_transition, report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    session = report_service_bundle["session"]
    notif = report_service_bundle["notification_service"]
    
    operator = _user(user_id=10, role=Role.OPERATOR, category_id=5)
    report = _report(report_id=1, category_id=5, status=ReportStatus.ASSIGNED)
    
    service.get_report = Mock(return_value=report)
    service._recipients = Mock(return_value=["mocked_user"])

    result = service.update_status(
        report_id=1, 
        operator=operator, 
        next_status_value=ReportStatus.IN_PROGRESS.value, 
        note="Lavori iniziati"
    )

    mock_ensure_transition.assert_called_once_with(ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS)
    assert result.status == ReportStatus.IN_PROGRESS
    repo.add_status_entry.assert_called_once_with(ANY)
    notif.notify_status_change.assert_called_once_with(
        recipients=["mocked_user"], report=report, body=ANY
    )
    session.commit.assert_called_once()


# ==============================================================================
# TEST: export_rows
# ==============================================================================


def test_export_rows_formats_data_correctly(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    
    report1 = _report(report_id=101, status=ReportStatus.IN_PROGRESS)
    report1.title = "Buca"
    report1.category.name = "Strade"
    
    repo.list_reports.return_value = [report1]

    rows = service.export_rows(category_id=5)

    repo.list_reports.assert_called_once_with(
        public_only=True,
        category_id=5,
        status=None,
        date_from=None,
        date_to=None,
        sort="desc"
    )
    
    assert len(rows) == 1
    assert rows[0] == {
        "id": 101,
        "title": "Buca",
        "category": "Strade",
        "status": ReportStatus.IN_PROGRESS.value,
        "created_at": "2024-01-01T12:00:00",
        "latitude": 45.0,
        "longitude": 9.0,
    }

def test_export_rows_empty_list(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    repo = report_service_bundle["report_repository"]
    repo.list_reports.return_value = []

    rows = service.export_rows()
    assert rows == []

def test_export_rows_empty_list(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    service.list_public_reports = Mock(return_value=[])

    rows = service.export_rows()
    assert rows == []


# ==============================================================================
# TEST: Helper Static Methods (is_public, _recipients, _ensure_operator...)
# ==============================================================================


@patch("participium.services.report_service.PUBLIC_VISIBLE_STATUSES", [ReportStatus.IN_PROGRESS])
def test_is_public() -> None:
    report_public = _report(status=ReportStatus.IN_PROGRESS)
    report_private = _report(status=ReportStatus.PENDING_APPROVAL)
    
    assert ReportService.is_public(report_public) is True
    assert ReportService.is_public(report_private) is False

def test_recipients_returns_correct_list(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    report = _report(reporter_id=10)
    
    follower_mock = Mock()
    follower_user = _user(user_id=20)
    follower_mock.user = follower_user
    report.followers = [follower_mock]
    
    # Simula un utente cancellato/none tra i follower per coprire `if recipient is not None`
    follower_none = Mock()
    follower_none.user = None
    report.followers.append(follower_none)

    recipients = service._recipients(report)
    
    assert len(recipients) == 2
    assert recipients[0].id == 10
    assert recipients[1].id == 20

def test_ensure_operator_category_access_admin_passes(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    admin = _user(user_id=10, role=Role.ADMIN)
    report = _report(category_id=5)
    
    # Non deve sollevare eccezioni
    service._ensure_operator_category_access(admin, report)

def test_ensure_operator_category_access_fails_for_citizen(report_service_bundle: dict[str, object]) -> None:
    service = report_service_bundle["service"]
    citizen = _user(user_id=10, role=Role.CITIZEN)
    report = _report(category_id=5)
    
    with pytest.raises(AuthorizationError, match="Only operators and admins can manage reports."):
        service._ensure_operator_category_access(citizen, report)