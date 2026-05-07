from __future__ import annotations
from unittest.mock import Mock, call

import pytest

from participium.models.enums import NotificationType
from participium.services.notification_service import NotificationService


pytestmark = pytest.mark.whitebox


# Structural tests for NotificationService.notify_status_change belong here.
# The current runnable smoke check is kept in test_wb_task06_smoke.py.

@pytest.fixture
def notification_service_setup():
    session = Mock()
    notification_repository = Mock()
    email_gateway = Mock()
    service = NotificationService(
        session=session,
        notification_repository=notification_repository,
        email_gateway=email_gateway,
    )
    
    service.create_notification = Mock()
    
    return {
        "service": service,
        "report": Mock(id=1),
        "body": "Report aggiornato."
    }

def test_notify_status_change_empty_recipients(notification_service_setup):
    setup = notification_service_setup
    service = setup["service"]
    
    service.notify_status_change([], setup["report"], setup["body"])
    
    service.create_notification.assert_not_called()

def test_notify_status_change_none_elements(notification_service_setup):
    setup = notification_service_setup
    service = setup["service"]
    
    service.notify_status_change([None, None], setup["report"], setup["body"])
    
    service.create_notification.assert_not_called()

def test_notify_status_change_duplicate_users(notification_service_setup):
    setup = notification_service_setup
    service = setup["service"]
    report = setup["report"]
    body = setup["body"]
    
    user1 = Mock(id=1)
    user1_duplicate = Mock(id=1)
    
    service.notify_status_change([user1, user1_duplicate], report, body)
    
    service.create_notification.assert_called_once_with(
        user1, 
        NotificationType.STATUS_CHANGE, 
        f"Report #{report.id} status updated", 
        body, 
        report=report
    )

def test_notify_status_change_loop_coverage(notification_service_setup):
    setup = notification_service_setup
    service = setup["service"]
    user = Mock(id=3)
    
    service.notify_status_change([user], setup["report"], setup["body"])
    
    service.create_notification.assert_called_once()