from __future__ import annotations

from participium.core.status_flow import ensure_transition_allowed

import pytest
from participium.models.enums import ReportStatus
from participium.core.exceptions import ValidationError

@pytest.mark.parametrize(
    "current_status, next_status",
    [
        #Test tutte le combinazioni vere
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
        (None, None),

        (None, ReportStatus.PENDING_APPROVAL),
        (None, ReportStatus.ASSIGNED),
        (None, ReportStatus.IN_PROGRESS),
        (None, ReportStatus.SUSPENDED),
        (None, ReportStatus.REJECTED),
        (None, ReportStatus.RESOLVED),


    ],
)

def test_allowed_transitions(current_status, next_status):
    assert ensure_transition_allowed(current_status, next_status) == True
    # == pytest.approx(expected_result) dove exp res è true

@pytest.mark.parametrize(
    "current_status,next_status",
    [
        #Test tutte le combinazioni che lanciano una eccezione
        (ReportStatus.PENDING_APPROVAL, ReportStatus.RESOLVED),
        (ReportStatus.PENDING_APPROVAL, ReportStatus.IN_PROGRESS),
        (ReportStatus.PENDING_APPROVAL, ReportStatus.SUSPENDED),

        (ReportStatus.ASSIGNED, ReportStatus.REJECTED),
        (ReportStatus.ASSIGNED, ReportStatus.PENDING_APPROVAL),

        (ReportStatus.IN_PROGRESS, ReportStatus.ASSIGNED),
        (ReportStatus.IN_PROGRESS, ReportStatus.REJECTED),
        (ReportStatus.IN_PROGRESS, ReportStatus.PENDING_APPROVAL),

        (ReportStatus.SUSPENDED, ReportStatus.ASSIGNED),
        (ReportStatus.SUSPENDED, ReportStatus.REJECTED),
        (ReportStatus.SUSPENDED, ReportStatus.PENDING_APPROVAL),

        (ReportStatus.REJECTED, ReportStatus.ASSIGNED),
        (ReportStatus.REJECTED, ReportStatus.IN_PROGRESS),
        (ReportStatus.REJECTED, ReportStatus.RESOLVED),
        (ReportStatus.REJECTED, ReportStatus.PENDING_APPROVAL),
        (ReportStatus.REJECTED, ReportStatus.SUSPENDED),

        (ReportStatus.RESOLVED, ReportStatus.ASSIGNED),
        (ReportStatus.RESOLVED, ReportStatus.IN_PROGRESS),
        (ReportStatus.RESOLVED, ReportStatus.REJECTED),
        (ReportStatus.RESOLVED, ReportStatus.PENDING_APPROVAL),
        (ReportStatus.RESOLVED, ReportStatus.SUSPENDED),

        (ReportStatus.PENDING_APPROVAL, None),
        (ReportStatus.ASSIGNED, None),
        (ReportStatus.IN_PROGRESS, None),
        (ReportStatus.SUSPENDED, None),
        (ReportStatus.REJECTED, None),
        (ReportStatus.RESOLVED, None),
        
    ],
)
def test_invalid_transitions(current_status, next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(current_status, next_status)

#devo fare i test sui tipi?
