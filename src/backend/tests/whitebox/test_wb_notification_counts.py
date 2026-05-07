from __future__ import annotations

import pytest

from participium.services.notification_service import NotificationService


pytestmark = pytest.mark.whitebox


# Structural tests for NotificationService.count_unread_message_notifications_by_report
# belong here. The current runnable smoke check is kept in test_wb_task06_smoke.py.
'''    def count_unread_message_notifications_by_report(self, user_id: int) -> dict[int, int]:
        notifications = self.notification_repository.list_unread_message_notifications(user_id=user_id)
        counts: dict[int, int] = {}
        for notification in notifications:
            if notification.report_id is None:
                continue
            counts[notification.report_id] = counts.get(notification.report_id, 0) + 1
        return counts '''

from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.models.notification import Notification
from participium.models.enums import NotificationType
from participium.services.notification_service import NotificationService


def _notification(*, notification_id: int, user_id: int, report_id: int | None) -> Notification:
    return Notification(
        id=notification_id,
        user_id=user_id,
        report_id=report_id,
        #type=NotificationType.MESSAGE,
        #title="Unread message notification",
        #body="Unread message",
        is_read=False,
    )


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
    }


@pytest.fixture
def empty_notifications_case(notification_service_bundle: dict[str, object],
) -> dict[str, object]:
    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = []

    return notification_service_bundle


@pytest.fixture
def single_valid_notification_case(notification_service_bundle: dict[str, object],
) -> dict[str, object]:
    notifications = [
        _notification(notification_id=101,user_id=10,report_id=20,)
    ]
    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = notifications
    notification_service_bundle["notifications"] = notifications

    return notification_service_bundle


@pytest.fixture
def single_none_notification_case(notification_service_bundle: dict[str, object],
) -> dict[str, object]:
    notifications = [
        _notification(notification_id=102,user_id=10,report_id=None,)
    ]

    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = notifications
    notification_service_bundle["notifications"] = notifications

    return notification_service_bundle


@pytest.fixture
def multiple_notifications_case(
    notification_service_bundle: dict[str, object],
) -> dict[str, object]:
    notifications = [
        _notification(notification_id=201,user_id=10,report_id=20,),
        _notification(notification_id=202,user_id=10,report_id=None,),
        _notification(notification_id=203,user_id=10,report_id=30,),
    ]

    notification_service_bundle["notification_repository"].list_unread_message_notifications.return_value = notifications
    notification_service_bundle["notifications"] = notifications

    return notification_service_bundle


@pytest.mark.skip(reason="Disabled.")
def test_count_empty_notifications(empty_notifications_case: dict[str, object],
) -> None:
    service = empty_notifications_case["service"]
    notification_repository = empty_notifications_case["notification_repository"]

    counts = service.count_unread_message_notifications_by_report(user_id=10)

    assert counts == {}

    notification_repository.list_unread_message_notifications.assert_called_once_with(
        user_id=10,
    )


@pytest.mark.skip(reason="Disabled.")
def test_count_single_valid_notification(single_valid_notification_case: dict[str, object],
) -> None:
    service = single_valid_notification_case["service"]

    counts = service.count_unread_message_notifications_by_report(user_id=10)

    assert counts == {
        20: 1,
    }


@pytest.mark.skip(reason="Disabled.")
def test_count_without_report_id(single_none_notification_case: dict[str, object],
) -> None:
    service = single_none_notification_case["service"]

    counts = service.count_unread_message_notifications_by_report(user_id=10)

    assert counts == {}


@pytest.mark.skip(reason="Disabled.")
def test_count_valid_report_id(multiple_notifications_case: dict[str, object],
) -> None:
    service = multiple_notifications_case["service"]

    counts = service.count_unread_message_notifications_by_report(user_id=10)

    assert counts == {
        20: 1,
        30: 1,
    }
