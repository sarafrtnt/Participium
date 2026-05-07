from __future__ import annotations

from unittest.mock import Mock
import pytest

from participium.models.enums import Role
from participium.models.user import User
from participium.models.message import Message
from participium.models.report import Report, ReportStatusHistory
from participium.services.messaging_service import MessagingService

# Marker obbligatorio per i test whitebox
pytestmark = pytest.mark.whitebox

# --- Domain Helpers (Stile professore) ---

def _user(*, user_id: int, role: Role) -> User:
    return User(id=user_id, role=role)

def _message(*, sender: User | None) -> Message:
    return Message(sender=sender)

def _history_event(*, changed_by: User | None) -> ReportStatusHistory:
    return ReportStatusHistory(changed_by=changed_by)

# --- Fixture Base (Bundle) ---

@pytest.fixture
def messaging_service_bundle() -> dict[str, object]:
    message_repository = Mock()
    service = MessagingService(
        session=Mock(),
        message_repository=message_repository,
    )
    return {
        "service": service,
        "message_repository": message_repository,
    }

# --- Fixtures di Scenario (Una per ogni Test T1-T7) ---

@pytest.fixture
def t1_case(messaging_service_bundle) -> dict[str, object]:
    reporter = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["report"] = Report(reporter=reporter)
    messaging_service_bundle["sender"] = _user(user_id=1, role=Role.ADMIN)
    messaging_service_bundle["expected"] = reporter
    return messaging_service_bundle

@pytest.fixture
def t2_case(messaging_service_bundle) -> dict[str, object]:
    op_user = _user(user_id=2, role=Role.OPERATOR)
    messaging_service_bundle["message_repository"].list_for_report.return_value = [_message(sender=op_user)]
    messaging_service_bundle["report"] = Report(id=100)
    messaging_service_bundle["sender"] = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["expected"] = op_user
    return messaging_service_bundle

@pytest.fixture
def t3_case(messaging_service_bundle) -> dict[str, object]:
    messaging_service_bundle["message_repository"].list_for_report.return_value = [_message(sender=_user(user_id=3, role=Role.CITIZEN))]
    messaging_service_bundle["report"] = Report(id=100, status_history=[])
    messaging_service_bundle["sender"] = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["expected"] = None
    return messaging_service_bundle

@pytest.fixture
def t4_case(messaging_service_bundle) -> dict[str, object]:
    messaging_service_bundle["message_repository"].list_for_report.return_value = [_message(sender=None)]
    messaging_service_bundle["report"] = Report(id=100, status_history=[])
    messaging_service_bundle["sender"] = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["expected"] = None
    return messaging_service_bundle

@pytest.fixture
def t5_case(messaging_service_bundle) -> dict[str, object]:
    op_user = _user(user_id=4, role=Role.OPERATOR)
    messaging_service_bundle["message_repository"].list_for_report.return_value = []
    messaging_service_bundle["report"] = Report(id=100, status_history=[_history_event(changed_by=op_user)])
    messaging_service_bundle["sender"] = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["expected"] = op_user
    return messaging_service_bundle

@pytest.fixture
def t6_case(messaging_service_bundle) -> dict[str, object]:
    messaging_service_bundle["message_repository"].list_for_report.return_value = []
    messaging_service_bundle["report"] = Report(id=100, status_history=[_history_event(changed_by=_user(user_id=5, role=Role.CITIZEN))])
    messaging_service_bundle["sender"] = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["expected"] = None
    return messaging_service_bundle

@pytest.fixture
def t7_case(messaging_service_bundle) -> dict[str, object]:
    messaging_service_bundle["message_repository"].list_for_report.return_value = []
    messaging_service_bundle["report"] = Report(id=100, status_history=[_history_event(changed_by=None)])
    messaging_service_bundle["sender"] = _user(user_id=10, role=Role.CITIZEN)
    messaging_service_bundle["expected"] = None
    return messaging_service_bundle


# --- Test Functions (T1 - T7) ---
# Ognuno riceve la sua fixture dedicata che ha già preparato i mock.

def test_resolve_recipient_t1_staff_sender(t1_case):
    """Esercita il percorso P1: Mittente ADMIN/OPERATOR."""
    service = t1_case["service"]
    report = t1_case["report"]
    sender = t1_case["sender"]
    expected = t1_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result == expected


def test_resolve_recipient_t2_message_match(t2_case):
    """Esercita il percorso P2: Match nel primo ciclo (messaggi)."""
    service = t2_case["service"]
    report = t2_case["report"]
    sender = t2_case["sender"]
    expected = t2_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result == expected


def test_resolve_recipient_t3_message_no_match_citizen(t3_case):
    """Esercita C3b=F: Il messaggio è di un cittadino, si prosegue."""
    service = t3_case["service"]
    report = t3_case["report"]
    sender = t3_case["sender"]
    expected = t3_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result == expected


def test_resolve_recipient_t4_message_short_circuit(t4_case):
    """Esercita C3a=F: Il messaggio non ha mittente (Short-circuit)."""
    service = t4_case["service"]
    report = t4_case["report"]
    sender = t4_case["sender"]
    expected = t4_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result is None


def test_resolve_recipient_t5_history_match(t5_case):
    """Esercita il percorso P3: Match nel secondo ciclo (cronologia)."""
    service = t5_case["service"]
    report = t5_case["report"]
    sender = t5_case["sender"]
    expected = t5_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result == expected


def test_resolve_recipient_t6_history_no_match_citizen(t6_case):
    """Esercita C5b=F: L'autore del cambio stato è un cittadino."""
    service = t6_case["service"]
    report = t6_case["report"]
    sender = t6_case["sender"]
    expected = t6_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result == expected


def test_resolve_recipient_t7_history_short_circuit(t7_case):
    """Esercita C5a=F: L'evento non ha autore (Short-circuit)."""
    service = t7_case["service"]
    report = t7_case["report"]
    sender = t7_case["sender"]
    expected = t7_case["expected"]

    result = service._resolve_recipient(report, sender)

    assert result is None