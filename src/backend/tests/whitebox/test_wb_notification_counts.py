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


