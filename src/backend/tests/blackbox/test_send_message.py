from __future__ import annotations


import pytest

from participium.models.user import User, Role
from participium.models.report import Report
from participium.models.message import Message
from participium.services.messaging_service import MessagingService
from participium.core.exceptions import AuthorizationError, ValidationError

@pytest.fixture
def seed_message_data() -> None:
    pass

CAT_GREEN = 1
CAT_LIGHTS = 2

CITIZEN_AUTHOR = User(id=1, role=Role.CITIZEN, username="author")
CITIZEN_STRANGER = User(id=2, role=Role.CITIZEN, username="stranger")
OPERATOR_GREEN = User(id=10, role=Role.OPERATOR, category_id=CAT_GREEN, username="op_verde")
OPERATOR_LIGHTS = User(id=11, role=Role.OPERATOR, category_id=CAT_LIGHTS, username="op_luci")
ADMIN_USER = User(id=99, role=Role.ADMIN, username="admin")

VALID_REPORT = Report(id=100, reporter_id=CITIZEN_AUTHOR.id, category_id=CAT_GREEN)
ORPHAN_REPORT = Report(id=404, reporter_id=None, category_id=None)

VALID_BODY = "Valid Message"
INVALID_BODY = "   "


@pytest.mark.parametrize(
    "report, sender, body, expected",
    [
        (VALID_REPORT, CITIZEN_AUTHOR, VALID_BODY, Message),           
        (VALID_REPORT, OPERATOR_GREEN, VALID_BODY, Message),
        (VALID_REPORT, ADMIN_USER, VALID_BODY, Message),               
        
        # AuthorizationError
        (VALID_REPORT, CITIZEN_STRANGER, VALID_BODY, AuthorizationError), # Citizen stranger tries to access the thread
        (VALID_REPORT, OPERATOR_LIGHTS, VALID_BODY, AuthorizationError), # Operator with different category of the report access the thred
        
        # ValidationError
        (VALID_REPORT, CITIZEN_AUTHOR, INVALID_BODY, ValidationError),   # Empty body
        (VALID_REPORT, CITIZEN_AUTHOR, "", ValidationError),             # Body is empty string
        (ORPHAN_REPORT, ADMIN_USER, VALID_BODY, ValidationError),        # Report with no reference
    ]
)
def test_send_message(report, sender, body, expected):
    service = MessagingService()
    
    if isinstance(expected, Message):
        result = service.send_message(report, sender, body)
        assert isinstance(result, Message)
    else:
        with pytest.raises(expected):
            service.send_message(report, sender, body)




