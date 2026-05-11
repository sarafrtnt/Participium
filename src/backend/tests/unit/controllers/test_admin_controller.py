import pytest
from unittest.mock import MagicMock
from participium.controllers.admin_controller import AdminController

# Fixture

@pytest.fixture
def mock_category_service():
    return MagicMock()

@pytest.fixture
def mock_user_service():
    return MagicMock()

@pytest.fixture
def mock_statistics_service():
    return MagicMock()

@pytest.fixture
def controller(mock_category_service, mock_user_service, mock_statistics_service):
    """Istanzia il controller iniettando i mock dei servizi."""
    return AdminController(
        category_service=mock_category_service,
        user_service=mock_user_service,
        statistics_service=mock_statistics_service
    )

# Test: Category Management
class TestAdminControllerCategories:
    
    def test_list_categories(self, controller, mock_category_service):
        # Setup
        mock_category_service.list_categories.return_value = ["cat1", "cat2"]
        
        # Act
        result = controller.list_categories(active_only=True)
        
        # Assert
        assert result == ["cat1", "cat2"]
        mock_category_service.list_categories.assert_called_once_with(active_only=True)

    def test_create_category(self, controller, mock_category_service):
        # Act
        controller.create_category("Nuova Categoria")
        
        # Assert
        mock_category_service.create_category.assert_called_once_with("Nuova Categoria")

    def test_update_category(self, controller, mock_category_service):
        # Setup
        payload = {"name": "Update Name", "is_active": False}
        
        # Act
        controller.update_category(1, payload)
        
        # Assert
        mock_category_service.update_category.assert_called_once_with(
            1, name="Update Name", is_active=False
        )


# Test: User Management
class TestAdminControllerUsers:

    def test_list_users(self, controller, mock_user_service):
        mock_user_service.list_users.return_value = ["user1"]
        
        result = controller.list_users()
        
        assert result == ["user1"]
        mock_user_service.list_users.assert_called_once()

    def test_create_user(self, controller, mock_user_service):
        payload = {"username": "testuser", "role": "admin"}
        
        controller.create_user(payload)
        
        mock_user_service.create_user.assert_called_once_with(payload)

    def test_update_user(self, controller, mock_user_service):
        payload = {"role": "operator"}
        
        controller.update_user(10, payload)
        
        mock_user_service.update_user.assert_called_once_with(10, payload)


# Test: Statistics
class TestAdminControllerStats:

    def test_admin_statistics(self, controller, mock_statistics_service):
        mock_statistics_service.admin_statistics.return_value = {"total": 10}
        
        result = controller.admin_statistics()
        
        assert result == {"total": 10}
        mock_statistics_service.admin_statistics.assert_called_once()