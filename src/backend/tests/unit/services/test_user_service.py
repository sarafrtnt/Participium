import pytest
from unittest.mock import MagicMock, patch
from werkzeug.datastructures import FileStorage

from participium.services.user_service import UserService
from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.enums import Role
from participium.models.user import User
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.models.message import Message


# --- FIXTURES ---

@pytest.fixture
def mock_session():
    return MagicMock()

@pytest.fixture
def mock_user_repo():
    return MagicMock()

@pytest.fixture
def mock_category_repo():
    return MagicMock()

@pytest.fixture
def mock_token_repo():
    return MagicMock()

@pytest.fixture
def mock_notification_repo():
    return MagicMock()

@pytest.fixture
def mock_storage_service():
    return MagicMock()

@pytest.fixture
def user_service(
    mock_session, mock_user_repo, mock_category_repo, 
    mock_token_repo, mock_notification_repo, mock_storage_service
):
    return UserService(
        session=mock_session,
        user_repository=mock_user_repo,
        category_repository=mock_category_repo,
        token_repository=mock_token_repo,
        notification_repository=mock_notification_repo,
        storage_service=mock_storage_service,
    )

@pytest.fixture
def dummy_user():
    """Utente completo per garantire la copertura di tutti i campi del modello."""
    return User(
        id=1,
        username="johndoe",
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        password_hash="hashed_123",
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True
    )


# --- TEST SUITE ---

class TestGetUser:
    def test_get_user_success(self, user_service, mock_user_repo, dummy_user):
        mock_user_repo.get_by_id.return_value = dummy_user
        result = user_service.get_user(1)
        assert result == dummy_user
        mock_user_repo.get_by_id.assert_called_once_with(1)

    def test_get_user_not_found(self, user_service, mock_user_repo):
        mock_user_repo.get_by_id.return_value = None
        with pytest.raises(NotFoundError, match="User not found."):
            user_service.get_user(999)


class TestListUsers:
    def test_list_users(self, user_service, mock_user_repo, dummy_user):
        mock_user_repo.list_all.return_value = [dummy_user]
        result = user_service.list_users()
        assert len(result) == 1
        assert result[0] == dummy_user


class TestUpdateProfile:
    def test_update_profile_full_success(self, user_service, mock_session, mock_user_repo, mock_storage_service, dummy_user):
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = None
        mock_file = MagicMock(spec=FileStorage)
        mock_file.filename = "avatar.png"
        mock_storage_service.save.return_value = "path/avatar.png"

        result = user_service.update_profile(
            user=dummy_user,
            username="newname",
            email="new@ex.com",
            profile_picture=mock_file
        )
        assert result.username == "newname"
        assert result.profile_picture_path == "path/avatar.png"
        mock_session.commit.assert_called_once()

    def test_update_profile_conflicts(self, user_service, mock_user_repo, dummy_user):
        # Username preso da un altro utente (id=2)
        mock_user_repo.get_by_username.return_value = MagicMock(id=2)
        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.update_profile(user=dummy_user, username="taken")
        
        # Email presa da un altro utente (id=2)
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = MagicMock(id=2)
        with pytest.raises(ValidationError, match="Email already in use."):
            user_service.update_profile(user=dummy_user, email="taken@ex.com")

    def test_update_profile_no_changes_branch(self, user_service, mock_session, dummy_user):
        """Copre i rami 'False' degli if (quando i parametri sono None)."""
        result = user_service.update_profile(user=dummy_user)
        assert result == dummy_user
        mock_session.commit.assert_called_once()


class TestDeleteAccount:
    def test_delete_account_full_coverage(self, user_service, mock_session, mock_user_repo, dummy_user):
        """Copre i rami di anonimizzazione messaggi (mittente e destinatario)."""
        msg_sender = MagicMock(spec=Message, sender_id=dummy_user.id, recipient_id=2)
        msg_recipient = MagicMock(spec=Message, sender_id=3, recipient_id=dummy_user.id)
        report = MagicMock(spec=Report, reporter_id=dummy_user.id, is_anonymous=False)
        
        mock_session.scalars.side_effect = [
            [report],           # reports
            [MagicMock()],      # followers
            [msg_sender, msg_recipient], # messages
            [MagicMock()]       # histories
        ]
        user_service.notification_repository.list_for_user.return_value = [MagicMock()]
        user_service.token_repository.list_for_user.return_value = [MagicMock()]

        user_service.delete_account(dummy_user)
        
        assert msg_sender.sender_id is None
        assert msg_recipient.recipient_id is None
        assert report.is_anonymous is True
        mock_user_repo.delete.assert_called_once()


class TestCreateUser:
    @patch("participium.services.user_service.hash_password")
    def test_create_user_success(self, mock_hash, user_service, mock_user_repo, mock_session):
        mock_hash.return_value = "hash"
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = None
        
        payload = {
            "username": "u", "first_name": "f", "last_name": "l", 
            "email": "e@e.com", "password": "p", "role": "citizen"
        }
        user_service.create_user(payload)
        mock_session.commit.assert_called_once()

    def test_create_user_conflicts(self, user_service, mock_user_repo):
        # Test Username preso (Linea 120-121)
        mock_user_repo.get_by_username.return_value = MagicMock()
        payload = {"username": "u", "first_name": "f", "last_name": "l", "email": "e", "password": "p", "role": "citizen"}
        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.create_user(payload)

        # Test Email presa (Linea 122-123)
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = MagicMock()
        with pytest.raises(ValidationError, match="Email already in use."):
            user_service.create_user(payload)


class TestUpdateUser:
    def test_update_user_full_coverage(self, user_service, mock_user_repo, mock_category_repo, mock_session, dummy_user):
        mock_user_repo.get_by_id.return_value = dummy_user
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = None
        mock_category_repo.get_by_id.return_value = MagicMock(is_active=True)

        # Payload con TUTTI i campi per coprire Linee 160-163
        payload = {
            "username": "new", "email": "new@ex.com", "role": "operator",
            "category_id": 1, "is_active": False, "email_notifications_enabled": False
        }
        user_service.update_user(1, payload)
        assert dummy_user.is_active is False
        assert dummy_user.email_notifications_enabled is False

    def test_update_user_conflicts(self, user_service, mock_user_repo, dummy_user):
        mock_user_repo.get_by_id.return_value = dummy_user
        # Conflitto Username (Linea 146-147)
        mock_user_repo.get_by_username.return_value = MagicMock(id=2)
        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.update_user(1, {"username": "taken"})

    def test_update_user_empty_payload_branch(self, user_service, mock_user_repo, dummy_user):
        """Copre i rami in cui il payload non ha chiavi."""
        mock_user_repo.get_by_id.return_value = dummy_user
        user_service.update_user(1, {})
        mock_user_repo.get_by_id.assert_called()


class TestPrivateMethods:
    def test_parse_role_all_cases(self, user_service):
        assert user_service._parse_role("citizen") == Role.CITIZEN
        with pytest.raises(ValidationError, match="Invalid user role."):
            user_service._parse_role("invalid")

    def test_resolve_category_coverage(self, user_service, mock_category_repo):
        # Caso non operatore
        assert user_service._resolve_operator_category(Role.CITIZEN, 1) is None
        
        # Caso ID mancante (Linea 177-178)
        with pytest.raises(ValidationError, match="Operator category is required."):
            user_service._resolve_operator_category(Role.OPERATOR, None)
            
        # Caso Categoria Inattiva (Linea 184-185)
        mock_category_repo.get_by_id.return_value = MagicMock(is_active=False)
        with pytest.raises(ValidationError, match="A valid active category is required for operators."):
            user_service._resolve_operator_category(Role.OPERATOR, 1)

    @pytest.mark.parametrize("bad_val", ["stringa", 99.9])
    def test_resolve_category_invalid_types(self, user_service, bad_val):
        """Evita il TypeError unhashable usando valori sicuri."""
        with pytest.raises(ValidationError, match="A valid active category is required for operators."):
            user_service._resolve_operator_category(Role.OPERATOR, bad_val)