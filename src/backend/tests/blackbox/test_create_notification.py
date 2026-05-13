from __future__ import annotations

import pytest

from participium.models.enums import NotificationType
from participium.models.notification import Notification
from participium.models.report import Report
from participium.models.user import User
from participium.services.notification_service import NotificationService


# Fake Infrastructure

class FakeNotificationRepo:
    def __init__(self):
        self.saved = []

    def add(self, notification: Notification):
        self.saved.append(notification)


class FakeSession:
    def commit(self):
        pass


class FakeEmailGateway:
    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.sent = []

    def send(self, email, title, body):
        if self.should_fail:
            raise Exception("Email error")
        self.sent.append((email, title, body))


# Fixture

@pytest.fixture
def user1():
    return User(
        id=1,
        username="user1",
        first_name="Mario",
        last_name="Rossi",
        email="user1@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )


@pytest.fixture
def user2():
    return User(
        id=2,
        username="user2",
        first_name="Luca",
        last_name="Verdi",
        email="user2@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=False,
    )


@pytest.fixture
def report1(user1):
    return Report(
        id=10,
        reporter_id=user1.id,
    )


@pytest.fixture
def service():
    return NotificationService(
        session=FakeSession(),
        notification_repository=FakeNotificationRepo(),
        email_gateway=FakeEmailGateway(),
    )


# Tests

# TC9-1
def test_create_notification_user_none(service):
    result = service.create_notification(
        user=None,
        notification_type=NotificationType.SYSTEM,
        title="Test",
        body="Test body",
        report=None,
    )

    assert result is None


# TC9-2
def test_create_notification_with_report(service, user1, report1):
    result = service.create_notification(
        user=user1,
        notification_type=NotificationType.STATUS_CHANGE,
        title="Aggiornamento",
        body="Stato cambiato",
        report=report1,
    )

    assert isinstance(result, Notification)
    assert result.user_id == user1.id
    assert result.report_id == report1.id
    assert result.title == "Aggiornamento"
    assert result.body == "Stato cambiato"
    assert result.is_read is False
    assert service.email_gateway.sent == [
        ("user1@example.com", "Aggiornamento", "Stato cambiato")
    ]


# TC9-3
def test_create_notification_without_report(service, user1):
    result = service.create_notification(
        user=user1,
        notification_type=NotificationType.MESSAGE,
        title="Messaggio",
        body="Contenuto",
        report=None,
    )

    assert isinstance(result, Notification)
    assert result.report_id is None
    assert service.email_gateway.sent == [
        ("user1@example.com", "Messaggio", "Contenuto")
    ]


# TC9-4
def test_create_notification_empty_title(service, user1):
    result = service.create_notification(
        user=user1,
        notification_type=NotificationType.MESSAGE,
        title="",
        body="Contenuto",
        report=None,
    )

    assert isinstance(result, Notification)
    assert result.title == ""


# TC9-5
def test_create_notification_empty_body(service, user1):
    result = service.create_notification(
        user=user1,
        notification_type=NotificationType.MESSAGE,
        title="Titolo",
        body="",
        report=None,
    )

    assert isinstance(result, Notification)
    assert result.body == ""


# TC9-6
def test_create_notification_email_disabled(service, user2):
    result = service.create_notification(
        user=user2,
        notification_type=NotificationType.MESSAGE,
        title="Test",
        body="Body",
        report=None,
    )

    assert isinstance(result, Notification)
    assert service.email_gateway.sent == []


# TC9-7
def test_create_notification_email_exception(user1):
    service = NotificationService(
        session=FakeSession(),
        notification_repository=FakeNotificationRepo(),
        email_gateway=FakeEmailGateway(should_fail=True),
    )

    result = service.create_notification(
        user=user1,
        notification_type=NotificationType.MESSAGE,
        title="Test",
        body="Body",
        report=None,
    )

    assert isinstance(result, Notification)
    assert service.email_gateway.sent == []