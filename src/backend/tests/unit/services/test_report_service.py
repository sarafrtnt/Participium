from __future__ import annotations

from datetime import datetime
from unittest.mock import ANY, MagicMock, patch

import pytest

from participium.core.exceptions import AuthorizationError, NotFoundError, ValidationError
from participium.models.enums import ReportStatus, Role
from participium.models.report import ReportFollower, ReportStatusHistory
from participium.services.report_service import ReportService


def make_user(
    *,
    user_id: int,
    role: Role = Role.CITIZEN,
    category_id: int | None = None,
):
    user = MagicMock()
    user.id = user_id
    user.role = role
    user.category_id = category_id
    return user


def make_category(
    *,
    category_id: int,
    name: str | None = None,
):
    category = MagicMock()
    category.id = category_id
    category.name = name or f"Category {category_id}"
    category.is_active = True
    return category


def make_report(
    *,
    report_id: int = 1,
    status: ReportStatus = ReportStatus.PENDING_APPROVAL,
    reporter_id: int = 10,
    category_id: int = 5,
):
    report = MagicMock()
    report.id = report_id
    report.status = status
    report.reporter_id = reporter_id
    report.category_id = category_id
    report.category = make_category(category_id=category_id)
    report.title = "Report title"
    report.created_at = datetime(2024, 1, 1, 12, 0, 0)
    report.latitude = 45.0
    report.longitude = 9.0
    report.reporter = make_user(user_id=reporter_id)
    report.followers = []
    return report


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def report_repository():
    return MagicMock()


@pytest.fixture
def category_repository():
    return MagicMock()


@pytest.fixture
def storage_service():
    return MagicMock()


@pytest.fixture
def notification_service():
    return MagicMock()


@pytest.fixture
def service(
    session,
    report_repository,
    category_repository,
    storage_service,
    notification_service,
):
    return ReportService(
        session=session,
        report_repository=report_repository,
        category_repository=category_repository,
        storage_service=storage_service,
        notification_service=notification_service,
    )


class TestListReports:
    def test_list_user_reports_delegates_to_repository(self, service, report_repository):
        user = make_user(user_id=42)
        report_repository.list_user_reports.return_value = ["report1", "report2"]

        result = service.list_user_reports(user)

        assert result == ["report1", "report2"]
        report_repository.list_user_reports.assert_called_once_with(42)

    def test_list_pending_reports_unpacks_filters(self, service, report_repository):
        date_from = datetime(2024, 1, 1)
        date_to = datetime(2024, 1, 31)
        filters = {
            "category_id": 5,
            "date_from": date_from,
            "date_to": date_to,
            "ignored": "value",
        }

        report_repository.list_pending.return_value = ["pending1"]

        result = service.list_pending_reports(filters)

        assert result == ["pending1"]
        report_repository.list_pending.assert_called_once_with(
            category_id=5,
            date_from=date_from,
            date_to=date_to,
        )

    def test_list_pending_reports_with_missing_filters_passes_none(
        self,
        service,
        report_repository,
    ):
        report_repository.list_pending.return_value = []

        result = service.list_pending_reports({})

        assert result == []
        report_repository.list_pending.assert_called_once_with(
            category_id=None,
            date_from=None,
            date_to=None,
        )

    def test_list_operator_reports_delegates_to_repository(
        self,
        service,
        report_repository,
    ):
        operator = make_user(
            user_id=1,
            role=Role.OPERATOR,
            category_id=5,
        )
        report_repository.list_operator_reports.return_value = ["assigned1"]

        result = service.list_operator_reports(operator)

        assert result == ["assigned1"]
        report_repository.list_operator_reports.assert_called_once_with(
            Role.OPERATOR,
            5,
        )


class TestGetReport:
    def test_get_report_returns_report(self, service, report_repository):
        report = make_report(report_id=1)
        report_repository.get_by_id.return_value = report

        result = service.get_report(1)

        assert result == report
        report_repository.get_by_id.assert_called_once_with(1)

    def test_get_report_raises_not_found(self, service, report_repository):
        report_repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="Report not found."):
            service.get_report(999)

        report_repository.get_by_id.assert_called_once_with(999)


class TestGetAccessibleReport:
    def test_public_report_is_accessible_without_user(self, service):
        report = make_report(status=ReportStatus.RESOLVED)

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=True)

        result = service.get_accessible_report(1, user=None)

        assert result == report
        service.get_report.assert_called_once_with(1)
        service.is_public.assert_called_once_with(report)

    def test_private_report_without_user_raises_authorization_error(self, service):
        report = make_report(status=ReportStatus.PENDING_APPROVAL)

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=False)

        with pytest.raises(
            AuthorizationError,
            match="You do not have access to this report.",
        ):
            service.get_accessible_report(1, user=None)

    def test_private_report_is_accessible_to_reporter(self, service):
        report = make_report(
            reporter_id=10,
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )
        user = make_user(
            user_id=10,
            role=Role.CITIZEN,
        )

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=False)

        result = service.get_accessible_report(1, user=user)

        assert result == report

    def test_private_report_is_accessible_to_admin(self, service):
        report = make_report(
            reporter_id=10,
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )
        admin = make_user(
            user_id=99,
            role=Role.ADMIN,
        )

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=False)

        result = service.get_accessible_report(1, user=admin)

        assert result == report

    def test_private_report_is_accessible_to_operator_same_category(self, service):
        report = make_report(
            reporter_id=10,
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )
        operator = make_user(
            user_id=50,
            role=Role.OPERATOR,
            category_id=5,
        )

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=False)

        result = service.get_accessible_report(1, user=operator)

        assert result == report

    def test_private_report_denies_other_citizen(self, service):
        report = make_report(
            reporter_id=10,
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )
        user = make_user(
            user_id=999,
            role=Role.CITIZEN,
        )

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=False)

        with pytest.raises(
            AuthorizationError,
            match="You do not have access to this report.",
        ):
            service.get_accessible_report(1, user=user)

    def test_private_report_denies_operator_wrong_category(self, service):
        report = make_report(
            reporter_id=10,
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )
        operator = make_user(
            user_id=50,
            role=Role.OPERATOR,
            category_id=8,
        )

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=False)

        with pytest.raises(
            AuthorizationError,
            match="You do not have access to this report.",
        ):
            service.get_accessible_report(1, user=operator)


class TestFollowReport:
    def test_follow_report_rejects_private_report(self, service):
        user = make_user(user_id=10)

        service.get_report = MagicMock(return_value=make_report())
        service.is_public = MagicMock(return_value=False)

        with pytest.raises(
            ValidationError,
            match="Only published reports can be followed.",
        ):
            service.follow_report(1, user)

    def test_follow_report_returns_report_if_already_following(
        self,
        service,
        report_repository,
        session,
    ):
        user = make_user(user_id=10)
        report = make_report(report_id=1)

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=True)
        report_repository.get_follower.return_value = MagicMock()

        result = service.follow_report(1, user)

        assert result == report
        report_repository.get_follower.assert_called_once_with(1, 10)
        report_repository.add_follower.assert_not_called()
        session.commit.assert_not_called()

    def test_follow_report_adds_follower_when_not_following(
        self,
        service,
        report_repository,
        session,
    ):
        user = make_user(user_id=10)
        report = make_report(report_id=1)

        service.get_report = MagicMock(return_value=report)
        service.is_public = MagicMock(return_value=True)
        report_repository.get_follower.return_value = None

        result = service.follow_report(1, user)

        assert result == report
        report_repository.add_follower.assert_called_once()

        follower = report_repository.add_follower.call_args.args[0]

        assert isinstance(follower, ReportFollower)
        assert follower.report_id == report.id
        assert follower.user_id == user.id
        session.commit.assert_called_once_with()


class TestUnfollowReport:
    def test_unfollow_report_removes_existing_follower(
        self,
        service,
        report_repository,
        session,
    ):
        user = make_user(user_id=10)
        report = make_report(report_id=1)
        follower = MagicMock()

        service.get_report = MagicMock(return_value=report)
        report_repository.get_follower.return_value = follower

        result = service.unfollow_report(1, user)

        assert result == report
        report_repository.get_follower.assert_called_once_with(1, 10)
        report_repository.remove_follower.assert_called_once_with(follower)
        session.commit.assert_called_once_with()

    def test_unfollow_report_is_idempotent_when_not_following(
        self,
        service,
        report_repository,
        session,
    ):
        user = make_user(user_id=10)
        report = make_report(report_id=1)

        service.get_report = MagicMock(return_value=report)
        report_repository.get_follower.return_value = None

        result = service.unfollow_report(1, user)

        assert result == report
        report_repository.get_follower.assert_called_once_with(1, 10)
        report_repository.remove_follower.assert_not_called()
        session.commit.assert_not_called()


class TestAssignReport:
    def test_assign_report_rejects_citizen(self, service):
        citizen = make_user(
            user_id=10,
            role=Role.CITIZEN,
        )

        with pytest.raises(
            AuthorizationError,
            match="Only operators or admins can assign reports.",
        ):
            service.assign_report(1, citizen)

    def test_assign_report_rejects_operator_wrong_category(self, service):
        operator = make_user(
            user_id=10,
            role=Role.OPERATOR,
            category_id=9,
        )
        report = make_report(
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )

        service.get_report = MagicMock(return_value=report)

        with pytest.raises(
            AuthorizationError,
            match="This report does not belong to your category.",
        ):
            service.assign_report(1, operator)

    def test_assign_report_rejects_non_pending_report(self, service):
        operator = make_user(
            user_id=10,
            role=Role.OPERATOR,
            category_id=5,
        )
        report = make_report(
            category_id=5,
            status=ReportStatus.ASSIGNED,
        )

        service.get_report = MagicMock(return_value=report)

        with pytest.raises(
            ValidationError,
            match="Only pending reports can be assigned.",
        ):
            service.assign_report(1, operator)

    def test_assign_report_success(
        self,
        service,
        report_repository,
        notification_service,
        session,
    ):
        operator = make_user(
            user_id=10,
            role=Role.OPERATOR,
            category_id=5,
        )
        report = make_report(
            report_id=1,
            category_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )

        service.get_report = MagicMock(return_value=report)
        service._recipients = MagicMock(return_value=["recipient"])

        result = service.assign_report(1, operator)

        assert result == report
        assert report.status == ReportStatus.ASSIGNED

        report_repository.add_status_entry.assert_called_once()
        status_entry = report_repository.add_status_entry.call_args.args[0]

        assert isinstance(status_entry, ReportStatusHistory)
        assert status_entry.report_id == report.id
        assert status_entry.previous_status == ReportStatus.PENDING_APPROVAL
        assert status_entry.new_status == ReportStatus.ASSIGNED
        assert status_entry.changed_by_id == operator.id

        notification_service.notify_status_change.assert_called_once_with(
            recipients=["recipient"],
            report=report,
            body=ANY,
        )
        session.commit.assert_called_once_with()


class TestExportRows:
    def test_export_rows_formats_report_data(self, service):
        report = make_report(
            report_id=101,
            status=ReportStatus.IN_PROGRESS,
        )
        report.title = "Buca"
        report.category.name = "Strade"

        service.list_public_reports = MagicMock(return_value=[report])

        rows = service.export_rows(category_id=5)

        assert rows == [
            {
                "id": 101,
                "title": "Buca",
                "category": "Strade",
                "status": ReportStatus.IN_PROGRESS.value,
                "created_at": "2024-01-01T12:00:00",
                "latitude": 45.0,
                "longitude": 9.0,
            }
        ]

        service.list_public_reports.assert_called_once_with(
            category_id=5,
            status=None,
            date_from=None,
            date_to=None,
            sort="desc",
        )

    def test_export_rows_returns_empty_list(self, service):
        service.list_public_reports = MagicMock(return_value=[])

        result = service.export_rows()

        assert result == []
        service.list_public_reports.assert_called_once_with(
            category_id=None,
            status=None,
            date_from=None,
            date_to=None,
            sort="desc",
        )


class TestHelpers:
    @patch(
        "participium.services.report_service.PUBLIC_VISIBLE_STATUSES",
        [ReportStatus.IN_PROGRESS],
    )
    def test_is_public_uses_public_visible_statuses(self):
        public_report = make_report(status=ReportStatus.IN_PROGRESS)
        private_report = make_report(status=ReportStatus.PENDING_APPROVAL)

        assert ReportService.is_public(public_report) is True
        assert ReportService.is_public(private_report) is False

    def test_recipients_returns_reporter_and_followers_excluding_none(self, service):
        reporter = make_user(user_id=10)
        follower_user = make_user(user_id=20)

        report = make_report(reporter_id=10)
        report.reporter = reporter

        valid_follower = MagicMock()
        valid_follower.user = follower_user

        empty_follower = MagicMock()
        empty_follower.user = None

        report.followers = [
            valid_follower,
            empty_follower,
        ]

        result = service._recipients(report)

        assert result == [
            reporter,
            follower_user,
        ]

    def test_ensure_operator_category_access_allows_admin(self, service):
        admin = make_user(
            user_id=1,
            role=Role.ADMIN,
        )
        report = make_report(category_id=5)

        service._ensure_operator_category_access(admin, report)

    def test_ensure_operator_category_access_rejects_non_operator(self, service):
        citizen = make_user(
            user_id=1,
            role=Role.CITIZEN,
        )
        report = make_report(category_id=5)

        with pytest.raises(
            AuthorizationError,
            match="Only operators and admins can manage reports.",
        ):
            service._ensure_operator_category_access(citizen, report)

    def test_ensure_operator_category_access_rejects_wrong_category(self, service):
        operator = make_user(
            user_id=1,
            role=Role.OPERATOR,
            category_id=99,
        )
        report = make_report(category_id=5)

        with pytest.raises(
            AuthorizationError,
            match="This report does not belong to your category.",
        ):
            service._ensure_operator_category_access(operator, report)