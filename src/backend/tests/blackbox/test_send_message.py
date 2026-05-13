import pytest

from participium.core.exceptions import AuthorizationError, ValidationError
from participium.models.enums import Role
from participium.models.message import Message
from participium.services.messaging_service import MessagingService


# Fake Infrastructure

class FakeUser:
    def __init__(self, id, role, category_id=None):
        self.id = id
        self.role = role
        self.category_id = category_id
        self.first_name = "Test"
        self.last_name = "User"
        self.username = "user"


class FakeReport:
    def __init__(
        self,
        id,
        reporter_id,
        category_id,
        reporter=None,
        status_history=None,
    ):
        self.id = id
        self.reporter_id = reporter_id
        self.category_id = category_id
        self.reporter = reporter
        self.status_history = status_history or []


class FakeMessage:
    def __init__(self, report_id, sender_id, recipient_id, body, sender=None):
        self.report_id = report_id
        self.sender_id = sender_id
        self.recipient_id = recipient_id
        self.body = body
        self.sender = sender


class FakeMessageRepo:
    def __init__(self, messages=None):
        self.messages = messages or []

    def list_for_report(self, report_id):
        return [m for m in self.messages if m.report_id == report_id]

    def add(self, message):
        self.messages.append(message)


class FakeNotification:
    def notify_new_message(self, *args, **kwargs):
        pass


class FakeSession:
    def commit(self):
        pass


# Test Data

VALID_BODY = "Valid message"

ADMIN_USER = FakeUser(99, Role.ADMIN)
OPERATOR_GREEN = FakeUser(10, Role.OPERATOR, category_id=1)
OPERATOR_LIGHTS = FakeUser(11, Role.OPERATOR, category_id=2)
CITIZEN_AUTHOR = FakeUser(1, Role.CITIZEN)
CITIZEN_STRANGER = FakeUser(2, Role.CITIZEN)

VALID_REPORT = FakeReport(
    id=1,
    reporter_id=CITIZEN_AUTHOR.id,
    category_id=1,
    reporter=CITIZEN_AUTHOR,
)

REPORT_NO_RECIPIENT = FakeReport(
    id=2,
    reporter_id=CITIZEN_AUTHOR.id,
    category_id=1,
    reporter=CITIZEN_AUTHOR,
)

REPORT_NO_REPORTER = FakeReport(
    id=3,
    reporter_id=None,
    category_id=1,
    reporter=None,
)


def make_service(messages=None):
    return MessagingService(
        session=FakeSession(),
        message_repository=FakeMessageRepo(messages),
        notification_service=FakeNotification(),
    )


# Tests

@pytest.mark.parametrize(
    "report, sender, body, messages, expected",
    [
        # TC7-01
        (
            VALID_REPORT,
            CITIZEN_AUTHOR,
            VALID_BODY,
            [
                FakeMessage(
                    report_id=1,
                    sender_id=ADMIN_USER.id,
                    recipient_id=CITIZEN_AUTHOR.id,
                    body="seed",
                    sender=ADMIN_USER,
                )
            ],
            Message,
        ),

        # TC7-02
        (
            VALID_REPORT,
            OPERATOR_GREEN,
            VALID_BODY,
            [],
            Message,
        ),

        # TC7-03
        (
            VALID_REPORT,
            ADMIN_USER,
            VALID_BODY,
            [],
            Message,
        ),

        # TC7-04
        (
            VALID_REPORT,
            CITIZEN_STRANGER,
            VALID_BODY,
            [],
            AuthorizationError,
        ),

        # TC7-05
        (
            VALID_REPORT,
            OPERATOR_LIGHTS,
            VALID_BODY,
            [],
            AuthorizationError,
        ),

        # TC7-06
        (
            VALID_REPORT,
            CITIZEN_AUTHOR,
            "",
            [],
            ValidationError,
        ),

        # TC7-07
        (
            VALID_REPORT,
            CITIZEN_AUTHOR,
            "   ",
            [],
            ValidationError,
        ),

        # TC7-08
        (
            REPORT_NO_RECIPIENT,
            CITIZEN_AUTHOR,
            VALID_BODY,
            [],
            ValidationError,
        ),

        # TC7-09
        (
            REPORT_NO_REPORTER,
            ADMIN_USER,
            VALID_BODY,
            [],
            ValidationError,
        ),
    ],
)
def test_send_message(report, sender, body, messages, expected):
    service = make_service(messages)

    if expected == Message:
        result = service.send_message(report, sender, body)

        assert isinstance(result, Message)
        assert result.report_id == report.id
        assert result.sender_id == sender.id
        assert result.body == body.strip()

    else:
        with pytest.raises(expected):
            service.send_message(report, sender, body)