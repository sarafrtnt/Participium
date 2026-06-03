from __future__ import annotations

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from participium.controllers.report_controller import (
    ReportController,
    ReportDetailContext,
)
from participium.models.enums import ReportStatus


@pytest.fixture
def report_service():
    return MagicMock()


@pytest.fixture
def messaging_service():
    return MagicMock()


@pytest.fixture
def notification_service():
    return MagicMock()


@pytest.fixture
def controller(report_service, messaging_service, notification_service):
    return ReportController(
        report_service=report_service,
        messaging_service=messaging_service,
        notification_service=notification_service,
    )


def test_list_public_reports_delegates_to_report_service(controller, report_service):
    date_from = datetime(2026, 1, 1)
    date_to = datetime(2026, 1, 31)
    report_service.list_public_reports.return_value = ["report1"]

    result = controller.list_public_reports(
        category_id=1,
        status=ReportStatus.RESOLVED,
        date_from=date_from,
        date_to=date_to,
        sort="asc",
    )

    assert result == ["report1"]
    report_service.list_public_reports.assert_called_once_with(
        category_id=1,
        status=ReportStatus.RESOLVED,
        date_from=date_from,
        date_to=date_to,
        sort="asc",
    )


def test_list_public_reports_uses_default_arguments(controller, report_service):
    report_service.list_public_reports.return_value = ["report1"]

    result = controller.list_public_reports()

    assert result == ["report1"]
    report_service.list_public_reports.assert_called_once_with(
        category_id=None,
        status=None,
        date_from=None,
        date_to=None,
        sort="desc",
    )


def test_list_user_reports_delegates_to_report_service(controller, report_service):
    user = MagicMock()
    report_service.list_user_reports.return_value = ["report1"]

    result = controller.list_user_reports(user)

    assert result == ["report1"]
    report_service.list_user_reports.assert_called_once_with(user)


def test_build_detail_context_with_message_access_marks_notifications_read(
    controller,
    report_service,
    messaging_service,
    notification_service,
):
    user = MagicMock(id=1)
    report = MagicMock(id=10)

    report_service.get_accessible_report.return_value = report
    messaging_service.can_access_thread.return_value = True

    result = controller.build_detail_context(10, user)

    assert isinstance(result, ReportDetailContext)
    assert result.report == report
    assert result.can_access_messages is True

    report_service.get_accessible_report.assert_called_once_with(10, user)
    messaging_service.can_access_thread.assert_called_once_with(report, user)
    notification_service.mark_report_message_notifications_as_read.assert_called_once_with(
        user.id,
        report.id,
    )


def test_build_detail_context_without_message_access_does_not_mark_notifications(
    controller,
    report_service,
    messaging_service,
    notification_service,
):
    user = MagicMock(id=1)
    report = MagicMock(id=10)

    report_service.get_accessible_report.return_value = report
    messaging_service.can_access_thread.return_value = False

    result = controller.build_detail_context(10, user)

    assert isinstance(result, ReportDetailContext)
    assert result.report == report
    assert result.can_access_messages is False

    report_service.get_accessible_report.assert_called_once_with(10, user)
    messaging_service.can_access_thread.assert_called_once_with(report, user)
    notification_service.mark_report_message_notifications_as_read.assert_not_called()


def test_build_detail_context_without_user_does_not_mark_notifications(
    controller,
    report_service,
    messaging_service,
    notification_service,
):
    report = MagicMock(id=10)

    report_service.get_accessible_report.return_value = report
    messaging_service.can_access_thread.return_value = True

    result = controller.build_detail_context(10, user=None)

    assert isinstance(result, ReportDetailContext)
    assert result.report == report
    assert result.can_access_messages is True

    report_service.get_accessible_report.assert_called_once_with(10, None)
    messaging_service.can_access_thread.assert_called_once_with(report, None)
    notification_service.mark_report_message_notifications_as_read.assert_not_called()


def test_create_report_delegates_to_report_service(controller, report_service):
    reporter = MagicMock()
    photos = [MagicMock()]
    report_service.create_report.return_value = "created_report"

    result = controller.create_report(
        reporter=reporter,
        category_id=1,
        title="Title",
        description="Description",
        latitude=45.0,
        longitude=7.0,
        photos=photos,
        is_anonymous=True,
    )

    assert result == "created_report"
    report_service.create_report.assert_called_once_with(
        reporter=reporter,
        category_id=1,
        title="Title",
        description="Description",
        latitude=45.0,
        longitude=7.0,
        photos=photos,
        is_anonymous=True,
    )


def test_create_report_uses_default_is_anonymous_false(controller, report_service):
    reporter = MagicMock()
    photos = []
    report_service.create_report.return_value = "created_report"

    result = controller.create_report(
        reporter=reporter,
        category_id=1,
        title="Title",
        description="Description",
        latitude=45.0,
        longitude=7.0,
        photos=photos,
    )

    assert result == "created_report"
    report_service.create_report.assert_called_once_with(
        reporter=reporter,
        category_id=1,
        title="Title",
        description="Description",
        latitude=45.0,
        longitude=7.0,
        photos=photos,
        is_anonymous=False,
    )


def test_follow_report_delegates_to_report_service(controller, report_service):
    user = MagicMock()
    report_service.follow_report.return_value = "followed_report"

    result = controller.follow_report(1, user)

    assert result == "followed_report"
    report_service.follow_report.assert_called_once_with(1, user)


def test_unfollow_report_delegates_to_report_service(controller, report_service):
    user = MagicMock()
    report_service.unfollow_report.return_value = "unfollowed_report"

    result = controller.unfollow_report(1, user)

    assert result == "unfollowed_report"
    report_service.unfollow_report.assert_called_once_with(1, user)


def test_export_rows_delegates_to_report_service(controller, report_service):
    date_from = datetime(2026, 1, 1)
    date_to = datetime(2026, 1, 31)
    report_service.export_rows.return_value = [{"id": 1}]

    result = controller.export_rows(
        category_id=1,
        status=ReportStatus.RESOLVED,
        date_from=date_from,
        date_to=date_to,
        sort="asc",
    )

    assert result == [{"id": 1}]
    report_service.export_rows.assert_called_once_with(
        category_id=1,
        status=ReportStatus.RESOLVED,
        date_from=date_from,
        date_to=date_to,
        sort="asc",
    )


def test_export_rows_uses_default_arguments(controller, report_service):
    report_service.export_rows.return_value = [{"id": 1}]

    result = controller.export_rows()

    assert result == [{"id": 1}]
    report_service.export_rows.assert_called_once_with(
        category_id=None,
        status=None,
        date_from=None,
        date_to=None,
        sort="desc",
    )


def test_list_messages_delegates_to_messaging_service(controller, messaging_service):
    report = MagicMock()
    user = MagicMock()
    messaging_service.list_messages.return_value = ["message1"]

    result = controller.list_messages(report, user)

    assert result == ["message1"]
    messaging_service.list_messages.assert_called_once_with(report, user)


def test_send_message_delegates_to_messaging_service(controller, messaging_service):
    report = MagicMock()
    sender = MagicMock()
    messaging_service.send_message.return_value = "created_message"

    result = controller.send_message(report, sender, "Body")

    assert result == "created_message"
    messaging_service.send_message.assert_called_once_with(report, sender, "Body")