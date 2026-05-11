import pytest
from unittest.mock import MagicMock
from participium.controllers.operator_controller import OperatorController, OperatorDashboardContext
from participium.models.enums import Role

# Fixture

@pytest.fixture
def mock_report_service():
    return MagicMock()

@pytest.fixture
def mock_notification_service():
    return MagicMock()

@pytest.fixture
def controller(mock_report_service, mock_notification_service):
    return OperatorController(
        report_service=mock_report_service,
        notification_service=mock_notification_service
    )


# Test: build_dashboard
class TestOperatorControllerDashboard:

    def test_build_dashboard_admin(self, controller, mock_report_service, mock_notification_service):
        """Verifica che l'Admin veda tutti i report pendenti senza filtro categoria."""
        admin = MagicMock(id=1, role=Role.ADMIN)
        filters = {"priority": "high"}
        
        # Setup mock returns
        mock_report_service.list_pending_reports.return_value = ["rep1", "rep2"]
        mock_report_service.list_operator_reports.return_value = ["assigned1"]
        mock_notification_service.count_unread_message_notifications_by_report.return_value = {101: 5}

        result = controller.build_dashboard(admin, filters)

        assert isinstance(result, OperatorDashboardContext)
        assert result.pending_reports == ["rep1", "rep2"]
        # Verifica che il filtro sia passato così com'è
        mock_report_service.list_pending_reports.assert_called_once_with(filters)

    def test_build_dashboard_operator(self, controller, mock_report_service):
        """Verifica che l'Operatore veda solo i report della sua categoria."""
        operator = MagicMock(id=2, role=Role.OPERATOR, category_id=10)
        
        controller.build_dashboard(operator, filters=None)

        # Verifica che sia stato aggiunto il category_id ai filtri (riga 45 del controller)
        expected_filters = {"category_id": 10}
        mock_report_service.list_pending_reports.assert_called_once_with(expected_filters)

    def test_build_dashboard_citizen_fallback(self, controller, mock_report_service):
        """Verifica il ramo di fallback dove il ruolo non è né Admin né Operatore."""
        citizen = MagicMock(id=3, role=Role.CITIZEN)
        
        result = controller.build_dashboard(citizen)
        
        # In questo caso pending_reports rimane una lista vuota (riga 40 del controller)
        assert result.pending_reports == []
        mock_report_service.list_pending_reports.assert_not_called()



# Test: Report Actions
class TestOperatorControllerActions:

    def test_assign_report(self, controller, mock_report_service):
        user = MagicMock()
        mock_report_service.assign_report.return_value = "assigned_report"
        
        result = controller.assign_report(101, user)
        
        assert result == "assigned_report"
        mock_report_service.assign_report.assert_called_once_with(101, user)

    def test_update_status(self, controller, mock_report_service):
        user = MagicMock()
        mock_report_service.update_status.return_value = "updated_report"
        
        result = controller.update_status(101, user, "resolved", note="Ottimo lavoro")
        
        assert result == "updated_report"
        mock_report_service.update_status.assert_called_once_with(
            101, user, "resolved", "Ottimo lavoro"
        )