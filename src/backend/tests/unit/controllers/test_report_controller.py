import pytest
from unittest.mock import MagicMock
from datetime import datetime
from participium.controllers.report_controller import ReportController, ReportDetailContext
from participium.models.enums import ReportStatus


# Fixture

@pytest.fixture
def mock_report_service():
    return MagicMock()

@pytest.fixture
def mock_messaging_service():
    return MagicMock()

@pytest.fixture
def mock_notification_service():
    return MagicMock()

@pytest.fixture
def controller(mock_report_service, mock_messaging_service, mock_notification_service):
    return ReportController(
        report_service=mock_report_service,
        messaging_service=mock_messaging_service,
        notification_service=mock_notification_service
    )



# Test: build_detail_context
class TestReportControllerDetail:

    def test_build_detail_context_access_granted(self, controller, mock_report_service, mock_messaging_service, mock_notification_service):
        mock_user = MagicMock(id=1)
        mock_report = MagicMock(id=10)
        mock_report_service.get_accessible_report.return_value = mock_report
        mock_messaging_service.can_access_thread.return_value = True

        result = controller.build_detail_context(10, mock_user)

        assert isinstance(result, ReportDetailContext)
        mock_notification_service.mark_report_message_notifications_as_read.assert_called_once_with(1, 10)

    def test_build_detail_context_access_denied(self, controller, mock_report_service, mock_messaging_service, mock_notification_service):
        mock_user = MagicMock(id=1)
        mock_report_service.get_accessible_report.return_value = MagicMock(id=10)
        mock_messaging_service.can_access_thread.return_value = False

        controller.build_detail_context(10, mock_user)
        mock_notification_service.mark_report_message_notifications_as_read.assert_not_called()

    def test_build_detail_context_no_user(self, controller, mock_report_service, mock_messaging_service, mock_notification_service):
        mock_report_service.get_accessible_report.return_value = MagicMock(id=10)
        mock_messaging_service.can_access_thread.return_value = True

        controller.build_detail_context(10, user=None)
        mock_notification_service.mark_report_message_notifications_as_read.assert_not_called()


# Test: Report Management
class TestReportControllerManagement:

    def test_list_public_reports(self, controller, mock_report_service):
        now = datetime.now()
        # Usiamo PENDING_APPROVAL che esiste nella tua Enum
        controller.list_public_reports(category_id=1, status=ReportStatus.PENDING_APPROVAL, date_from=now)
        
        mock_report_service.list_public_reports.assert_called_once_with(
            category_id=1, 
            status=ReportStatus.PENDING_APPROVAL, 
            date_from=now, 
            date_to=None, 
            sort="desc"
        )

    def test_list_user_reports(self, controller, mock_report_service):
        mock_user = MagicMock()
        controller.list_user_reports(mock_user)
        mock_report_service.list_user_reports.assert_called_once_with(mock_user)

    def test_create_report(self, controller, mock_report_service):
        mock_user = MagicMock()
        controller.create_report(mock_user, 1, "T", "D", 0.0, 0.0, [])
        mock_report_service.create_report.assert_called_once()

    def test_export_rows(self, controller, mock_report_service):
        # Usiamo RESOLVED che esiste nella tua Enum
        controller.export_rows(status=ReportStatus.RESOLVED)
        mock_report_service.export_rows.assert_called_once_with(
            category_id=None,
            status=ReportStatus.RESOLVED,
            date_from=None,
            date_to=None,
            sort="desc"
        )


# Test: Messaging & Social
class TestReportControllerSocial:

    def test_follow_report(self, controller, mock_report_service):
        mock_user = MagicMock()
        controller.follow_report(1, mock_user)
        mock_report_service.follow_report.assert_called_once_with(1, mock_user)

    def test_unfollow_report(self, controller, mock_report_service):
        mock_user = MagicMock()
        controller.unfollow_report(1, mock_user)
        mock_report_service.unfollow_report.assert_called_once_with(1, mock_user)

    def test_list_messages(self, controller, mock_messaging_service):
        m_r, m_u = MagicMock(), MagicMock()
        controller.list_messages(m_r, m_u)
        mock_messaging_service.list_messages.assert_called_once_with(m_r, m_u)

    def test_send_message(self, controller, mock_messaging_service):
        m_r, m_u = MagicMock(), MagicMock()
        controller.send_message(m_r, m_u, "Body")
        mock_messaging_service.send_message.assert_called_once_with(m_r, m_u, "Body")