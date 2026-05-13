from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.core.exceptions import AuthorizationError, NotFoundError
from participium.models.enums import NotificationType
from participium.models.notification import Notification
from participium.models.report import Report
from participium.models.user import User
from participium.services.notification_service import NotificationService

#set up? 
@pytest.fixture
def notification_service_bundle() -> dict[str, object]:
    session = Mock()
    notification_repository = Mock()
    email_gateway = Mock()

    service = NotificationService(
        session=session,
        notification_repository=notification_repository,
        email_gateway=email_gateway,
    )

    return {
        "service": service,
        "session": session,
        "notification_repository": notification_repository,
        "email_gateway": email_gateway,
    }

@pytest.fixture
def user() -> User:
    return User(
        id=10,
        username="mario.rossi",
        first_name="Mario",
        last_name="Rossi",
        email="mario@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )

@pytest.fixture
def report() -> Report:
    return Report(
        id=20,
        title="Lampione rotto",
    )

#TEST
#create
def test_create_notification_returns_none_when_user_is_none(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]

    notification = service.create_notification(
        None,
        NotificationType.MESSAGE,
        "Title",
        "Body",
    )

    assert notification is None

def test_create_notification_creates_notification_and_sends_email(
    notification_service_bundle: dict[str, object],
    user: User,
    report: Report,
) -> None:
    service = notification_service_bundle["service"]
    notification_repository = notification_service_bundle["notification_repository"]
    email_gateway = notification_service_bundle["email_gateway"]

    notification = service.create_notification(
        user,
        NotificationType.MESSAGE,
        "Title",
        "Body",
        report=report,
    )

    assert isinstance(notification, Notification)

    assert notification.user_id == user.id
    assert notification.report_id == report.id
    assert notification.type == NotificationType.MESSAGE
    assert notification.title == "Title"
    assert notification.body == "Body"
    assert notification.is_read is False

    notification_repository.add.assert_called_once_with(notification)

    email_gateway.send.assert_called_once_with(
        user.email,
        "Title",
        "Body",
    )

def test_create_notification_does_not_send_email_when_disabled(
    notification_service_bundle: dict[str, object],
    user: User,
) -> None:
    service = notification_service_bundle["service"]
    email_gateway = notification_service_bundle["email_gateway"]

    user.email_notifications_enabled = False

    service.create_notification(
        user,
        NotificationType.MESSAGE,
        "Title",
        "Body",
    )

    email_gateway.send.assert_not_called()

def test_create_notification_swallows_email_gateway_exceptions(
    notification_service_bundle: dict[str, object],
    user: User,
) -> None:
    service = notification_service_bundle["service"]
    email_gateway = notification_service_bundle["email_gateway"]

    email_gateway.send.side_effect = Exception("SMTP failure")

    notification = service.create_notification(
        user,
        NotificationType.MESSAGE,
        "Title",
        "Body",
    )

    assert notification is not None

#TEST
#notify

def test_notify_new_message_delegates_to_create_notification(
    notification_service_bundle: dict[str, object],
    user: User,
    report: Report,
) -> None:
    service = notification_service_bundle["service"]

    service.create_notification = Mock()

    service.notify_new_message(
        recipient=user,
        report=report,
        sender_name="Luigi",
        body="Hello",
    )

    service.create_notification.assert_called_once_with(
        user,
        NotificationType.MESSAGE,
        f"New message on report #{report.id}",
        "Luigi: Hello",
        report=report,
    )

#test
#list

def test_list_notifications_returns_repository_result(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    notification_repository = notification_service_bundle["notification_repository"]

    notifications = [Mock(), Mock()]

    notification_repository.list_for_user.return_value = notifications

    result = service.list_notifications(user_id=10)

    assert result == notifications

    notification_repository.list_for_user.assert_called_once_with(10)

#test
#get user

def test_get_user_notification_raises_not_found(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    notification_repository = notification_service_bundle["notification_repository"]

    notification_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        service.get_user_notification(user_id=10, notification_id=99)

def test_get_user_notification_raises_authorization_error(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    notification_repository = notification_service_bundle["notification_repository"]

    notification = Mock()
    notification.user_id = 999

    notification_repository.get_by_id.return_value = notification

    with pytest.raises(AuthorizationError):
        service.get_user_notification(user_id=10, notification_id=99)

def test_get_user_notification_returns_notification(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    notification_repository = notification_service_bundle["notification_repository"]

    notification = Mock()
    notification.user_id = 10

    notification_repository.get_by_id.return_value = notification

    result = service.get_user_notification(user_id=10, notification_id=99)

    assert result == notification

#test
#mark

def test_mark_as_read_marks_notification_and_commits(
    notification_service_bundle: dict[str, object],
) -> None:
    service = notification_service_bundle["service"]
    session = notification_service_bundle["session"]

    notification = Mock()
    notification.is_read = False

    result = service.mark_as_read(notification)

    assert notification.is_read is True
    assert result == notification

    session.commit.assert_called_once_with()
