from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import AuthorizationError, NotFoundError
from participium.models.enums import NotificationType
from participium.services.notification_service import NotificationService


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def notification_repository():
    return MagicMock()


@pytest.fixture
def email_gateway():
    return MagicMock()


@pytest.fixture
def service(session, notification_repository, email_gateway):
    return NotificationService(
        session=session,
        notification_repository=notification_repository,
        email_gateway=email_gateway,
    )


class TestNotifyNewMessage:
    def test_notify_new_message_delegates_to_create_notification(self, service):
        recipient = MagicMock()
        report = MagicMock()
        report.id = 20

        service.create_notification = MagicMock()

        service.notify_new_message(
            recipient=recipient,
            report=report,
            sender_name="Luigi",
            body="Hello",
        )

        service.create_notification.assert_called_once_with(
            recipient,
            NotificationType.MESSAGE,
            "New message on report #20",
            "Luigi: Hello",
            report=report,
        )

    def test_notify_new_message_accepts_none_recipient(self, service):
        report = MagicMock()
        report.id = 20

        service.create_notification = MagicMock()

        service.notify_new_message(
            recipient=None,
            report=report,
            sender_name="Luigi",
            body="Hello",
        )

        service.create_notification.assert_called_once_with(
            None,
            NotificationType.MESSAGE,
            "New message on report #20",
            "Luigi: Hello",
            report=report,
        )


class TestListNotifications:
    def test_list_notifications_returns_repository_result(
        self,
        service,
        notification_repository,
    ):
        notifications = [
            MagicMock(),
            MagicMock(),
        ]
        notification_repository.list_for_user.return_value = notifications

        result = service.list_notifications(user_id=10)

        assert result == notifications
        notification_repository.list_for_user.assert_called_once_with(10)


class TestMarkReportMessageNotificationsAsRead:
    def test_marks_notifications_as_read_and_commits(
        self,
        service,
        notification_repository,
        session,
    ):
        first_notification = MagicMock()
        first_notification.is_read = False

        second_notification = MagicMock()
        second_notification.is_read = False

        notification_repository.list_unread_message_notifications.return_value = [
            first_notification,
            second_notification,
        ]

        result = service.mark_report_message_notifications_as_read(
            user_id=10,
            report_id=20,
        )

        assert result == 2
        assert first_notification.is_read is True
        assert second_notification.is_read is True

        notification_repository.list_unread_message_notifications.assert_called_once_with(
            user_id=10,
            report_id=20,
        )
        session.commit.assert_called_once_with()

    def test_returns_zero_and_does_not_commit_when_no_notifications(
        self,
        service,
        notification_repository,
        session,
    ):
        notification_repository.list_unread_message_notifications.return_value = []

        result = service.mark_report_message_notifications_as_read(
            user_id=10,
            report_id=20,
        )

        assert result == 0

        notification_repository.list_unread_message_notifications.assert_called_once_with(
            user_id=10,
            report_id=20,
        )
        session.commit.assert_not_called()


class TestGetUserNotification:
    def test_raises_not_found_when_notification_does_not_exist(
        self,
        service,
        notification_repository,
    ):
        notification_repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="Notification not found."):
            service.get_user_notification(
                user_id=10,
                notification_id=99,
            )

        notification_repository.get_by_id.assert_called_once_with(99)

    def test_raises_authorization_error_when_notification_belongs_to_other_user(
        self,
        service,
        notification_repository,
    ):
        notification = MagicMock()
        notification.user_id = 999

        notification_repository.get_by_id.return_value = notification

        with pytest.raises(
            AuthorizationError,
            match="You cannot access this notification.",
        ):
            service.get_user_notification(
                user_id=10,
                notification_id=99,
            )

        notification_repository.get_by_id.assert_called_once_with(99)

    def test_returns_notification_when_user_matches(
        self,
        service,
        notification_repository,
    ):
        notification = MagicMock()
        notification.user_id = 10

        notification_repository.get_by_id.return_value = notification

        result = service.get_user_notification(
            user_id=10,
            notification_id=99,
        )

        assert result == notification
        notification_repository.get_by_id.assert_called_once_with(99)


class TestMarkAsRead:
    def test_mark_as_read_sets_notification_read_and_commits(
        self,
        service,
        session,
    ):
        notification = MagicMock()
        notification.is_read = False

        result = service.mark_as_read(notification)

        assert result == notification
        assert notification.is_read is True
        session.commit.assert_called_once_with()