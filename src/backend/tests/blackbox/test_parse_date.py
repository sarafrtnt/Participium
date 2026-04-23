from __future__ import annotations

from participium.core.utils import parse_date
import pytest
from datetime import datetime


@pytest.mark.parametrize(
    "tc_id, value, expected_result, expected_exception",
    [
        # Casi di successo e gestione input vuoti
        ("TC-01", None, None, None),
        ("TC-02", "", None, None),
        ("TC-03", "2026-04-18T10:00:00", datetime(2026, 4, 18, 10, 0, 0), None),
        ("TC-04", "2026-04-18", datetime(2026, 4, 18), None),
        # Casi che lanciano eccezione ValueError
        ("TC-05", "18-04-2026", None, ValueError),
        ("TC-06", "2026-13-01", None, ValueError),
        ("TC-07", "non-una-data", None, ValueError),
    ],
)
def test_parse_date(tc_id, value, expected_result, expected_exception):
    
    if expected_exception:
        with pytest.raises(expected_exception):
            parse_date(value)
    else:
        assert parse_date(value) == expected_result