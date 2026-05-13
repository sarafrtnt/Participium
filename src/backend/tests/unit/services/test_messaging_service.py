import pytest
from unittest.mock import MagicMock

from participium.core.exceptions import AuthorizationError, ValidationError
from participium.models.enums import Role
from participium.services.messaging_service import MessagingService


@pytest.fixture
def mock_session():
    return MagicMock()

@pytest.fixture
def mock_message_repo():
    return MagicMock()

@pytest.fixture
def mock_notification_service():
    return MagicMock()

@pytest.fixture
def service(mock_session, mock_message_repo, mock_notification_service):
    """Crea il MessagingService iniettando dipendenze finte (Mock)."""
    return MessagingService(
        session=mock_session,
        report_repository=MagicMock(),
        message_repository=mock_message_repo,
        notification_service=mock_notification_service,
    )

@pytest.fixture
def mock_report():
    return MagicMock(id=1, category_id=10, reporter_id=100)


class TestCanAccessThread:
    def test_no_user(self, service, mock_report):
        assert service.can_access_thread(mock_report, None) is False

    def test_admin_user(self, service, mock_report):
        admin = MagicMock(role=Role.ADMIN)
        assert service.can_access_thread(mock_report, admin) is True

    def test_operator_matching_category(self, service, mock_report):
        operator = MagicMock(role=Role.OPERATOR, category_id=10)
        assert service.can_access_thread(mock_report, operator) is True

    def test_operator_wrong_category(self, service, mock_report):
        operator = MagicMock(role=Role.OPERATOR, category_id=99)
        assert service.can_access_thread(mock_report, operator) is False

    def test_citizen_author(self, service, mock_report):
        citizen = MagicMock(role=Role.CITIZEN, id=100)
        assert service.can_access_thread(mock_report, citizen) is True

    def test_citizen_stranger(self, service, mock_report):
        citizen = MagicMock(role=Role.CITIZEN, id=999)
        assert service.can_access_thread(mock_report, citizen) is False


class TestEnsureAccess:
    def test_ensure_access_granted(self, service, mock_report):
        """L'utente ha i permessi, la funzione fa return senza errori."""
        user = MagicMock()
        service.can_access_thread = MagicMock(return_value=True)
        
        # Non deve lanciare eccezioni
        service._ensure_access(mock_report, user)
        
    def test_ensure_access_denied(self, service, mock_report):
        """L'utente NON ha i permessi, solleva AuthorizationError."""
        user = MagicMock()
        service.can_access_thread = MagicMock(return_value=False)
        
        with pytest.raises(AuthorizationError, match="You do not have access"):
            service._ensure_access(mock_report, user)


class TestListMessages:
    def test_list_messages_success(self, service, mock_report):
        user = MagicMock()
        service._ensure_access = MagicMock() # Mockiamo il controllo accessi
        service.message_repository.list_for_report.return_value = ["msg1", "msg2"]

        result = service.list_messages(mock_report, user)
        
        assert result == ["msg1", "msg2"]
        service.message_repository.list_for_report.assert_called_once_with(mock_report.id)


class TestSendMessage:
    def test_send_message_success(self, service, mock_report):
        sender = MagicMock(id=1)
        recipient = MagicMock(id=2)
        
        service._ensure_access = MagicMock()
        service._resolve_recipient = MagicMock(return_value=recipient)
        service._sender_name = MagicMock(return_value="Mario")

        result = service.send_message(mock_report, sender, "  Testo pulito  ")

        assert result.body == "Testo pulito"
        service.message_repository.add.assert_called_once()
        service.notification_service.notify_new_message.assert_called_once()
        service.session.commit.assert_called_once()

    def test_send_message_empty_body(self, service, mock_report):
        sender = MagicMock()
        service._ensure_access = MagicMock()

        with pytest.raises(ValidationError, match="Message body cannot be empty"):
            service.send_message(mock_report, sender, "   ")

    def test_send_message_no_recipient(self, service, mock_report):
        sender = MagicMock()
        service._ensure_access = MagicMock()
        service._resolve_recipient = MagicMock(return_value=None)

        with pytest.raises(ValidationError, match="No recipient available"):
            service.send_message(mock_report, sender, "Ciao")


class TestResolveRecipient:
    def test_admin_sends(self, service, mock_report):
        sender = MagicMock(role=Role.ADMIN)
        assert service._resolve_recipient(mock_report, sender) == mock_report.reporter

    def test_find_in_messages(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        operator = MagicMock(role=Role.OPERATOR)
        msg_from_op = MagicMock(sender=operator)
        
        service.message_repository.list_for_report.return_value = [msg_from_op]
        assert service._resolve_recipient(mock_report, sender) == operator

    def test_find_in_history(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        operator = MagicMock(role=Role.OPERATOR)
        history_event = MagicMock(changed_by=operator)
        
        service.message_repository.list_for_report.return_value = []
        mock_report.status_history = [history_event]
        
        assert service._resolve_recipient(mock_report, sender) == operator

    def test_unresolvable(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        service.message_repository.list_for_report.return_value = []
        mock_report.status_history = []
        
        assert service._resolve_recipient(mock_report, sender) is None

    # --- I 4 test aggiunti per coprire i rami False (gialli) degli "and" ---
    def test_find_in_messages_sender_is_none(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        msg_none = MagicMock(sender=None)
        service.message_repository.list_for_report.return_value = [msg_none]
        mock_report.status_history = []
        assert service._resolve_recipient(mock_report, sender) is None

    def test_find_in_messages_sender_is_citizen(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        citizen_sender = MagicMock(role=Role.CITIZEN)
        msg_citizen = MagicMock(sender=citizen_sender)
        service.message_repository.list_for_report.return_value = [msg_citizen]
        mock_report.status_history = []
        assert service._resolve_recipient(mock_report, sender) is None

    def test_find_in_history_changed_by_is_none(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        service.message_repository.list_for_report.return_value = []
        event_none = MagicMock(changed_by=None)
        mock_report.status_history = [event_none]
        assert service._resolve_recipient(mock_report, sender) is None

    def test_find_in_history_changed_by_citizen(self, service, mock_report):
        sender = MagicMock(role=Role.CITIZEN)
        service.message_repository.list_for_report.return_value = []
        citizen_changer = MagicMock(role=Role.CITIZEN)
        event_citizen = MagicMock(changed_by=citizen_changer)
        mock_report.status_history = [event_citizen]
        assert service._resolve_recipient(mock_report, sender) is None

class TestSenderName:
    def test_full_name(self, service):
        sender = MagicMock(first_name="Mario", last_name="Rossi", username="marior")
        assert service._sender_name(sender) == "Mario Rossi"

    def test_missing_last_name(self, service):
        sender = MagicMock(first_name="Mario", last_name="", username="marior")
        assert service._sender_name(sender) == "Mario"

    def test_fallback_to_username(self, service):
        # Se first_name e last_name sono stringhe vuote
        sender = MagicMock(first_name="  ", last_name="  ", username="marior")
        assert service._sender_name(sender) == "marior"