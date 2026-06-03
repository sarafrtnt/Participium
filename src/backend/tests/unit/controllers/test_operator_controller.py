from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.controllers.operator_controller import (
    OperatorController,
    OperatorDashboardContext,
)
from participium.models.enums import Role


@pytest.fixture
def report_service():
    return MagicMock()


@pytest.fixture
def notification_service():
    return MagicMock()


@pytest.fixture
def controller(report_service, notification_service):
    return OperatorController(
        report_service=report_service,
        notification_service=notification_service,
    )


def test_build_dashboard_admin_uses_filters_without_category_override(
    controller,
    report_service,
    notification_service,
):
    admin = MagicMock(id=1, role=Role.ADMIN)
    filters = {"priority": "high"}

    report_service.list_pending_reports.return_value = ["pending1", "pending2"]
    report_service.list_operator_reports.return_value = ["assigned1"]
    notification_service.count_unread_message_notifications_by_report.return_value = {
        101: 5,
    }

    result = controller.build_dashboard(admin, filters)

    assert isinstance(result, OperatorDashboardContext)
    assert result.pending_reports == ["pending1", "pending2"]
    assert result.assigned_reports == ["assigned1"]
    assert result.unread_message_counts == {101: 5}

    report_service.list_pending_reports.assert_called_once_with(filters)
    report_service.list_operator_reports.assert_called_once_with(admin)
    notification_service.count_unread_message_notifications_by_report.assert_called_once_with(
        admin.id
    )


def test_build_dashboard_operator_adds_category_filter(
    controller,
    report_service,
    notification_service,
):
    operator = MagicMock(id=2, role=Role.OPERATOR, category_id=10)
    filters = {"status": "pending"}

    report_service.list_pending_reports.return_value = ["pending1"]
    report_service.list_operator_reports.return_value = ["assigned1"]
    notification_service.count_unread_message_notifications_by_report.return_value = {}

    result = controller.build_dashboard(operator, filters)

    assert isinstance(result, OperatorDashboardContext)
    assert result.pending_reports == ["pending1"]
    assert result.assigned_reports == ["assigned1"]
    assert result.unread_message_counts == {}

    report_service.list_pending_reports.assert_called_once_with(
        {
            "status": "pending",
            "category_id": 10,
        }
    )
    report_service.list_operator_reports.assert_called_once_with(operator)
    notification_service.count_unread_message_notifications_by_report.assert_called_once_with(
        operator.id
    )


def test_build_dashboard_operator_without_filters_uses_category_only(
    controller,
    report_service,
    notification_service,
):
    operator = MagicMock(id=2, role=Role.OPERATOR, category_id=10)

    report_service.list_pending_reports.return_value = ["pending1"]
    report_service.list_operator_reports.return_value = ["assigned1"]
    notification_service.count_unread_message_notifications_by_report.return_value = {
        200: 1,
    }

    result = controller.build_dashboard(operator)

    assert isinstance(result, OperatorDashboardContext)
    assert result.pending_reports == ["pending1"]
    assert result.assigned_reports == ["assigned1"]
    assert result.unread_message_counts == {200: 1}

    report_service.list_pending_reports.assert_called_once_with(
        {
            "category_id": 10,
        }
    )
    report_service.list_operator_reports.assert_called_once_with(operator)
    notification_service.count_unread_message_notifications_by_report.assert_called_once_with(
        operator.id
    )


def test_build_dashboard_unsupported_role_has_no_pending_reports(
    controller,
    report_service,
    notification_service,
):
    user = MagicMock(id=3, role=Role.CITIZEN)

    report_service.list_operator_reports.return_value = ["assigned1"]
    notification_service.count_unread_message_notifications_by_report.return_value = {
        300: 2,
    }

    result = controller.build_dashboard(user)

    assert isinstance(result, OperatorDashboardContext)
    assert result.pending_reports == []
    assert result.assigned_reports == ["assigned1"]
    assert result.unread_message_counts == {300: 2}

    report_service.list_pending_reports.assert_not_called()
    report_service.list_operator_reports.assert_called_once_with(user)
    notification_service.count_unread_message_notifications_by_report.assert_called_once_with(
        user.id
    )


def test_assign_report_delegates_to_report_service(controller, report_service):
    operator = MagicMock()
    report_service.assign_report.return_value = "assigned_report"

    result = controller.assign_report(101, operator)

    assert result == "assigned_report"
    report_service.assign_report.assert_called_once_with(101, operator)


def test_update_status_delegates_to_report_service(controller, report_service):
    operator = MagicMock()
    report_service.update_status.return_value = "updated_report"

    result = controller.update_status(
        report_id=101,
        operator=operator,
        next_status_value="resolved",
        note="Ottimo lavoro",
    )

    assert result == "updated_report"
    report_service.update_status.assert_called_once_with(
        101,
        operator,
        "resolved",
        "Ottimo lavoro",
    )


def test_update_status_without_note_delegates_none(controller, report_service):
    operator = MagicMock()
    report_service.update_status.return_value = "updated_report"

    result = controller.update_status(
        report_id=101,
        operator=operator,
        next_status_value="assigned",
    )

    assert result == "updated_report"
    report_service.update_status.assert_called_once_with(
        101,
        operator,
        "assigned",
        None,
    )