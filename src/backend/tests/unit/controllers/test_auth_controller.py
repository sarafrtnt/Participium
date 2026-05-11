import pytest
from unittest.mock import MagicMock
from participium.controllers.auth_controller import AuthController


# Fixture

@pytest.fixture
def mock_auth_service():
    """Mock del servizio di autenticazione."""
    return MagicMock()

@pytest.fixture
def controller(mock_auth_service):
    """Istanzia l'AuthController iniettando il mock."""
    return AuthController(auth_service=mock_auth_service)


# TEST: Auth Methods
class TestAuthController:

    def test_register(self, controller, mock_auth_service):
        """Verifica la registrazione utente e il ritorno della tupla (User, Token)."""
        # Setup
        payload = {"email": "test@studenti.polito.it", "password": "password123"}
        base_url = "https://test.it/verify"
        mock_user = MagicMock()
        # Il servizio restituisce una tupla: l'utente e il token (o None)
        mock_auth_service.register_user.return_value = (mock_user, "token_segreto")

        # Act
        user_result, token_result = controller.register(payload, verification_base_url=base_url)

        # Assert
        assert user_result == mock_user
        assert token_result == "token_segreto"
        mock_auth_service.register_user.assert_called_once_with(payload, base_url)

    def test_verify_email(self, controller, mock_auth_service):
        """Verifica che il token di verifica venga passato correttamente."""
        token = "abc-123-token"
        mock_user = MagicMock()
        mock_auth_service.verify_email.return_value = mock_user

        result = controller.verify_email(token)

        assert result == mock_user
        mock_auth_service.verify_email.assert_called_once_with(token)

    def test_login(self, controller, mock_auth_service):
        """Verifica l'autenticazione tramite identifier e password."""
        identifier = "s355009"
        password = "super_password"
        mock_user = MagicMock()
        mock_auth_service.authenticate.return_value = mock_user

        result = controller.login(identifier, password)

        assert result == mock_user
        mock_auth_service.authenticate.assert_called_once_with(identifier, password)