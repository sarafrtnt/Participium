from __future__ import annotations
import pytest
from participium.core.status_flow import ensure_transition_allowed
from participium.models.enums import ReportStatus
from participium.core.exceptions import ValidationError

@pytest.mark.parametrize(
    "current_status, next_status",
    [
        # TEST TRANSIZIONI PERMESSE (EC4, EC5, TCB3-1, TCB3-3, TCB3-4) ---
        (ReportStatus.PENDING_APPROVAL, ReportStatus.PENDING_APPROVAL),
        (ReportStatus.PENDING_APPROVAL, ReportStatus.ASSIGNED),
        (ReportStatus.PENDING_APPROVAL, ReportStatus.REJECTED),
        (ReportStatus.ASSIGNED, ReportStatus.ASSIGNED),
        (ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS),
        (ReportStatus.ASSIGNED, ReportStatus.SUSPENDED),
        (ReportStatus.ASSIGNED, ReportStatus.RESOLVED),
        (ReportStatus.IN_PROGRESS, ReportStatus.IN_PROGRESS),
        (ReportStatus.IN_PROGRESS, ReportStatus.SUSPENDED),
        (ReportStatus.IN_PROGRESS, ReportStatus.RESOLVED),
        (ReportStatus.SUSPENDED, ReportStatus.SUSPENDED),
        (ReportStatus.SUSPENDED, ReportStatus.IN_PROGRESS),
        (ReportStatus.SUSPENDED, ReportStatus.RESOLVED),
        (ReportStatus.REJECTED, ReportStatus.REJECTED),
        (ReportStatus.RESOLVED, ReportStatus.RESOLVED),
    ],
)
def test_allowed_transitions(current_status, next_status):
    """Verifica che tutte le transizioni lecite restituiscano True"""
    assert ensure_transition_allowed(current_status, next_status) is True

@pytest.mark.parametrize(
    "current_status, next_status",
    [
        # TEST TRANSIZIONI VIETATE (EC6, EC7, TCB3-2) ---
        (ReportStatus.PENDING_APPROVAL, ReportStatus.RESOLVED),
        (ReportStatus.PENDING_APPROVAL, ReportStatus.IN_PROGRESS),
        (ReportStatus.ASSIGNED, ReportStatus.REJECTED),
        (ReportStatus.IN_PROGRESS, ReportStatus.ASSIGNED),
        (ReportStatus.RESOLVED, ReportStatus.ASSIGNED),
        (ReportStatus.RESOLVED, ReportStatus.IN_PROGRESS), # TCB3-2
    ],
)
def test_invalid_transitions(current_status, next_status):
    """Verifica che le transizioni logiche errate sollevino ValidationError"""
    with pytest.raises(ValidationError):
        ensure_transition_allowed(current_status, next_status)

@pytest.mark.parametrize(
    "current_status, next_status",
    [
        # TEST ROBUSTEZZA TIPI (EC2, EC3, TCB3-5) ---
        (None, ReportStatus.ASSIGNED),                # EC2
        (ReportStatus.PENDING_APPROVAL, None),        # EC2
        ("PENDING_APPROVAL", ReportStatus.ASSIGNED),   # EC3 / TCB3-5
        (123, ReportStatus.ASSIGNED),                 # EC3
        (ReportStatus.PENDING_APPROVAL, 45.5),        # EC3
    ],
)
def test_type_error_transitions(current_status, next_status):
    """Verifica che input di tipo errato sollevino ValidationError"""
    with pytest.raises(ValidationError):
        ensure_transition_allowed(current_status, next_status)