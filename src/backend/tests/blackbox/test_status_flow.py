from __future__ import annotations

import pytest

from participium.core.status_flow import ensure_transition_allowed
from participium.core.exceptions import ValidationError
from participium.models.enums import ReportStatus

# Valid transitions

@pytest.mark.parametrize(
    "current_status, next_status",
    [
        (ReportStatus.PENDING_APPROVAL, ReportStatus.PENDING_APPROVAL),  # TC3-01
        (ReportStatus.PENDING_APPROVAL, ReportStatus.ASSIGNED),          # TC3-02
        (ReportStatus.PENDING_APPROVAL, ReportStatus.REJECTED),          # TC3-03

        (ReportStatus.ASSIGNED, ReportStatus.ASSIGNED),                  # TC3-06
        (ReportStatus.ASSIGNED, ReportStatus.IN_PROGRESS),               # TC3-07
        (ReportStatus.ASSIGNED, ReportStatus.SUSPENDED),                 # TC3-08
        (ReportStatus.ASSIGNED, ReportStatus.RESOLVED),                  # TC3-10

        (ReportStatus.IN_PROGRESS, ReportStatus.IN_PROGRESS),            # TC3-11
        (ReportStatus.IN_PROGRESS, ReportStatus.SUSPENDED),             # TC3-12
        (ReportStatus.IN_PROGRESS, ReportStatus.RESOLVED),              # TC3-13

        (ReportStatus.SUSPENDED, ReportStatus.SUSPENDED),              # TC3-19
        (ReportStatus.SUSPENDED, ReportStatus.IN_PROGRESS),             # TC3-20
        (ReportStatus.SUSPENDED, ReportStatus.RESOLVED),               # TC3-21

        (ReportStatus.REJECTED, ReportStatus.REJECTED),                # TC3-25
        (ReportStatus.RESOLVED, ReportStatus.RESOLVED),                # TC3-31
    ],
)
def test_allowed_transitions(current_status, next_status):
    assert ensure_transition_allowed(current_status, next_status) is True


# Invalid transitions

@pytest.mark.parametrize(
    "current_status, next_status",
    [
        (ReportStatus.PENDING_APPROVAL, ReportStatus.IN_PROGRESS),   # TC3-04
        (ReportStatus.PENDING_APPROVAL, ReportStatus.RESOLVED),      # TC3-05
        (ReportStatus.PENDING_APPROVAL, ReportStatus.SUSPENDED),     # TC3-17

        (ReportStatus.ASSIGNED, ReportStatus.PENDING_APPROVAL),      # TC3-09
        (ReportStatus.ASSIGNED, ReportStatus.REJECTED),              # TC3-18

        (ReportStatus.IN_PROGRESS, ReportStatus.ASSIGNED),           # TC3-14
        (ReportStatus.IN_PROGRESS, ReportStatus.REJECTED),           # TC3-15
        (ReportStatus.IN_PROGRESS, ReportStatus.PENDING_APPROVAL),   # TC3-16

        (ReportStatus.SUSPENDED, ReportStatus.ASSIGNED),             # TC3-22
        (ReportStatus.SUSPENDED, ReportStatus.REJECTED),             # TC3-23
        (ReportStatus.SUSPENDED, ReportStatus.PENDING_APPROVAL),     # TC3-24

        (ReportStatus.REJECTED, ReportStatus.IN_PROGRESS),           # TC3-26
        (ReportStatus.REJECTED, ReportStatus.RESOLVED),              # TC3-27
        (ReportStatus.REJECTED, ReportStatus.ASSIGNED),              # TC3-28
        (ReportStatus.REJECTED, ReportStatus.SUSPENDED),             # TC3-29
        (ReportStatus.REJECTED, ReportStatus.PENDING_APPROVAL),      # TC3-30

        (ReportStatus.RESOLVED, ReportStatus.IN_PROGRESS),           # TC3-32
        (ReportStatus.RESOLVED, ReportStatus.REJECTED),              # TC3-33
        (ReportStatus.RESOLVED, ReportStatus.ASSIGNED),              # TC3-34
        (ReportStatus.RESOLVED, ReportStatus.SUSPENDED),             # TC3-35
        (ReportStatus.RESOLVED, ReportStatus.PENDING_APPROVAL),      # TC3-36
    ],
)
def test_invalid_transitions(current_status, next_status):
    with pytest.raises(ValidationError):
        ensure_transition_allowed(current_status, next_status)


# Out of Domain
def test_none_none():
    # TC3-37
    assert ensure_transition_allowed(None, None) is True


