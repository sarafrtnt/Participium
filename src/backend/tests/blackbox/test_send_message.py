from __future__ import annotations

import pytest

from participium.models.user import User, Role
from participium.models.report import Report
from participium.models.message import Message
from participium.services.messaging_service import MessagingService
from participium.core.exceptions import AuthorizationError, ValidationError

from unittest.mock import Mock


# DA RIVEDERE LA FIXTURE
@pytest.fixture(autouse=True)
def seed_message_data(monkeypatch):
    
    mock_session = Mock()
    mock_msg_repo = Mock()
    mock_notif_svc = Mock()

    service_instance = MessagingService()
    service_instance.session = mock_session
    service_instance.message_repository = mock_msg_repo
    service_instance.notification_service = mock_notif_svc

    def mock_ensure_access(report, sender):

        if sender.id == CITIZEN_STRANGER.id:
            raise AuthorizationError("Citizen cannot access this thread")
        if sender.id == OPERATOR_LIGHTS.id:
            raise AuthorizationError("Operator category mismatch")
    

    def mock_resolve_recipient(report, sender):

        if report.id == 404:
            return None

        return ADMIN_USER


    service_instance._ensure_access = mock_ensure_access
    service_instance._resolve_recipient = mock_resolve_recipient
    service_instance._sender_name = lambda s: s.username

    monkeypatch.setattr(MessagingService, "send_message", service_instance.send_message)*/

CAT_GREEN = 1
CAT_LIGHTS = 2

CITIZEN_AUTHOR = User(id=1, role=Role.CITIZEN, username="author")
CITIZEN_STRANGER = User(id=2, role=Role.CITIZEN, username="stranger")
OPERATOR_GREEN = User(id=10, role=Role.OPERATOR, category_id=CAT_GREEN, username="op_verde")
OPERATOR_LIGHTS = User(id=11, role=Role.OPERATOR, category_id=CAT_LIGHTS, username="op_luci")
ADMIN_USER = User(id=99, role=Role.ADMIN, username="admin")

VALID_REPORT = Report(id=100, reporter_id=CITIZEN_AUTHOR.id, category_id=CAT_GREEN)
REPORT_NO_CAT = Report(id=404, category_id=None)
REPORT_NO_REP = Report(id=404, reporter_id=None)


VALID_BODY = "Valid Message"


INVALID_MESSAGE = Message(recipient=None)


@pytest.mark.parametrize(
    "report, sender, body, expected",
    [
        (VALID_REPORT, CITIZEN_AUTHOR, VALID_BODY, Message),           
        (VALID_REPORT, OPERATOR_GREEN, VALID_BODY, Message),
        (VALID_REPORT, ADMIN_USER, VALID_BODY, Message),               
        
        # AuthorizationError
        (VALID_REPORT, CITIZEN_STRANGER, VALID_BODY, AuthorizationError), # Citizen stranger tries to access the thread
        (VALID_REPORT, OPERATOR_LIGHTS, VALID_BODY, AuthorizationError), # Operator with different category of the report access the thread
        
        # ValidationError
        (VALID_REPORT, CITIZEN_AUTHOR, "   ", ValidationError),   # Empty body
        (VALID_REPORT, CITIZEN_AUTHOR, "", ValidationError),             # Body is empty string
        (REPORT_NO_CAT, ADMIN_USER, VALID_BODY, ValidationError),        # Report with no category_id (recipient cannot be resolved)
        (REPORT_NO_REP, ADMIN_USER, VALID_BODY, ValidationError),        # Report with no reporter_id (recipient cannot be resolved)
        
    ]
)
def test_send_message(report, sender, body, expected):
    service = MessagingService()
    
    if expected == Message:
        result = service.send_message(report, sender, body)
        assert isinstance(result, Message)
        assert result.sender_id == sender.id
        assert result.recipient is not None
    else:
        with pytest.raises(expected):
            service.send_message(report, sender, body)




