from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import AuthorizationError
from participium.models.enums import Role
from participium.services.messaging_service import MessagingService


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def message_repository():
    return MagicMock()


@pytest.fixture
def notification_service():
    return MagicMock()


@pytest.fixture
def service(session, message_repository, notification_service):
    return MessagingService(
        session=session,
        report_repository=MagicMock(),
        message_repository=message_repository,
        notification_service=notification_service,
    )


@pytest.fixture
def report():
    report = MagicMock()
    report.id = 1
    report.category_id = 10
    report.reporter_id = 100
    return report


class TestCanAccessThread:
    def test_no_user_cannot_access_thread(self, service, report):
        result = service.can_access_thread(report, None)

        assert result is False

    def test_admin_can_access_thread(self, service, report):
        user = MagicMock()
        user.role = Role.ADMIN

        result = service.can_access_thread(report, user)

        assert result is True

    def test_operator_with_matching_category_can_access_thread(self, service, report):
        user = MagicMock()
        user.role = Role.OPERATOR
        user.category_id = 10

        result = service.can_access_thread(report, user)

        assert result is True

    def test_operator_with_different_category_cannot_access_thread(self, service, report):
        user = MagicMock()
        user.role = Role.OPERATOR
        user.category_id = 99
        user.id = 200

        result = service.can_access_thread(report, user)

        assert result is False

    def test_reporter_can_access_thread(self, service, report):
        user = MagicMock()
        user.role = Role.CITIZEN
        user.id = 100

        result = service.can_access_thread(report, user)

        assert result is True

    def test_other_citizen_cannot_access_thread(self, service, report):
        user = MagicMock()
        user.role = Role.CITIZEN
        user.id = 999

        result = service.can_access_thread(report, user)

        assert result is False


class TestListMessages:
    def test_list_messages_returns_messages_for_authorized_user(
        self,
        service,
        message_repository,
        report,
    ):
        user = MagicMock()
        user.role = Role.CITIZEN
        user.id = report.reporter_id

        message_repository.list_for_report.return_value = ["message1", "message2"]

        result = service.list_messages(report, user)

        assert result == ["message1", "message2"]
        message_repository.list_for_report.assert_called_once_with(report.id)

    def test_list_messages_raises_authorization_error_for_unauthorized_user(
        self,
        service,
        message_repository,
        report,
    ):
        user = MagicMock()
        user.role = Role.CITIZEN
        user.id = 999

        with pytest.raises(AuthorizationError):
            service.list_messages(report, user)

        message_repository.list_for_report.assert_not_called()


class TestSenderName:
    def test_sender_name_uses_first_name_and_last_name(self, service):
        sender = MagicMock()
        sender.first_name = "Mario"
        sender.last_name = "Rossi"
        sender.username = "marior"

        result = service._sender_name(sender)

        assert result == "Mario Rossi"

    def test_sender_name_uses_only_first_name_when_last_name_missing(self, service):
        sender = MagicMock()
        sender.first_name = "Mario"
        sender.last_name = ""
        sender.username = "marior"

        result = service._sender_name(sender)

        assert result == "Mario"

    def test_sender_name_falls_back_to_username_when_name_is_blank(self, service):
        sender = MagicMock()
        sender.first_name = "  "
        sender.last_name = "  "
        sender.username = "marior"

        result = service._sender_name(sender)

        assert result == "marior"