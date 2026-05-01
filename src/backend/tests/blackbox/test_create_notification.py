from __future__ import annotations
from mailbox import Message
from participium.models.enums import NotificationType, ReportStatus
from participium.models.notification import Notification
from participium.models.report import Report, ReportFollower, ReportPhoto, ReportStatusHistory
from participium.models.user import User

from unittest.mock import MagicMock
from participium.services.notification_service import NotificationService
import pytest

USER_RECEIVER_1 = User(id=1,)

USER_RECEIVER_2 = User(id=2,)

ACTIVE_REPORT = Report(id=1,)

@pytest.mark.parametrize("user, notification_type, title, body, report, expected_status", [
    (USER_RECEIVER_1, NotificationType.STATUS_CHANGE, "Aggiornamento Stato", "Stato segnalazione aggiornato", ACTIVE_REPORT, "success"),
    (USER_RECEIVER_2, NotificationType.MESSAGE, "Nuovo Messaggio", "Aggiornamento conversazione operatore", None, "success"),
    (None, NotificationType.SYSTEM, "Creazione Account", "Creazione account avvenuta", None, None),
    (USER_RECEIVER_2, NotificationType.MESSAGE, "", "Aggiornamento conversazione operatore", None, "success"),
    (USER_RECEIVER_2, NotificationType.MESSAGE, "Nuovo Messaggio", "", None, "success"),
])

def test_create_notification_logic(user, notification_type, title, body, report, expected_status):
    repo_mock = MagicMock()
    email_mock = MagicMock()

    service = NotificationService()
    service.notification_repository = repo_mock
    service.email_gateway = email_mock

    result = service.create_notification(
        user=user,
        notification_type=notification_type,
        title=title,
        body=body,
        report=report
    )

    if expected_status == "success":
        if report == None:
            assert result.report_id is None
        else: 
            assert result.report_id == report.id

        assert isinstance(result, Notification)
        assert result.user_id == user.id
        assert result.title == title
        assert result.type == notification_type
        assert result.body == body
    else: 
        assert result is None
    
@pytest.mark.parametrize("email_enabled, simulate_error, expect_call", [
    (True, False, True),
    (False, False, False), 
    (True, True, True),    
])

def test_notification_email_behavior(email_enabled, simulate_error, expect_call):
    
    user = User(
        id=1, 
        email="test@example.com", 
        email_notifications_enabled=email_enabled
    )
    
    repo_mock = MagicMock()
    email_mock = MagicMock()
    
    if simulate_error:
        email_mock.send.side_effect = Exception("Connection Refused")
    
    service = NotificationService()
    service.notification_repository = repo_mock
    service.email_gateway = email_mock

    result = service.create_notification(
        user=user,
        notification_type=NotificationType.MESSAGE,
        title="Test",
        body="Test Body"
    )

    assert result is not None
    
    if expect_call:
        email_mock.send.assert_called_once_with(user.email, "Test", "Test Body")
    else:
        email_mock.send.assert_not_called()