import pytest
from unittest.mock import MagicMock
from participium.controllers.user_controller import UserController

# Fixtures

@pytest.fixture
def mock_user_service():
    return MagicMock()

@pytest.fixture
def mock_notification_service():
    return MagicMock()

@pytest.fixture
def controller(mock_user_service, mock_notification_service):
    """Istanzia lo UserController con i servizi mockati."""
    return UserController(
        user_service=mock_user_service,
        notification_service=mock_notification_service
    )


# Test: Profile & Account Management
class TestUserControllerProfile:

    def test_update_profile(self, controller, mock_user_service):
        """Verifica che tutti i parametri vengano passati correttamente al servizio."""
        mock_user = MagicMock()
        mock_file = MagicMock() # Simula FileStorage
        
        controller.update_profile(
            user=mock_user,
            username="new_user",
            first_name="Mario",
            last_name="Rossi",
            email_notifications_enabled=True,
            profile_picture=mock_file
        )

        mock_user_service.update_profile.assert_called_once_with(
            user=mock_user,
            username="new_user",
            first_name="Mario",
            last_name="Rossi",
            email_notifications_enabled=True,
            profile_picture=mock_file
        )

    def test_delete_account(self, controller, mock_user_service):
        mock_user = MagicMock()
        controller.delete_account(mock_user)
        mock_user_service.delete_account.assert_called_once_with(mock_user)


# Test: Admin-like User Management
class TestUserControllerAdminActions:

    def test_list_users(self, controller, mock_user_service):
        mock_user_service.list_users.return_value = ["user1", "user2"]
        result = controller.list_users()
        assert result == ["user1", "user2"]
        mock_user_service.list_users.assert_called_once()

    def test_create_user(self, controller, mock_user_service):
        payload = {"email": "test@test.it", "role": "citizen"}
        controller.create_user(payload)
        mock_user_service.create_user.assert_called_once_with(payload)

    def test_update_user(self, controller, mock_user_service):
        payload = {"role": "admin"}
        controller.update_user(5, payload)
        mock_user_service.update_user.assert_called_once_with(5, payload)


# Test: Notification Management
class TestUserControllerNotifications:

    def test_list_notifications(self, controller, mock_notification_service):
        mock_notification_service.list_notifications.return_value = ["notif1"]
        result = controller.list_notifications(user_id=1)
        assert result == ["notif1"]
        mock_notification_service.list_notifications.assert_called_once_with(1)

    def test_get_notification_for_user(self, controller, mock_notification_service):
        controller.get_notification_for_user(user_id=1, notification_id=10)
        mock_notification_service.get_user_notification.assert_called_once_with(1, 10)

    def test_mark_notification_as_read(self, controller, mock_notification_service):
        mock_notif = MagicMock()
        controller.mark_notification_as_read(mock_notif)
        mock_notification_service.mark_as_read.assert_called_once_with(mock_notif)