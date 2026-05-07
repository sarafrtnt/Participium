from __future__ import annotations
from datetime import datetime

import pytest

from participium.core.utils import parse_date

@pytest.mark.parametrize("value, expected", [
    ("2026-04-19T11:42:00", datetime(2026, 4, 19, 11, 42, 0)), # TC-01
    ("", None),                     # TC-02
    (None, None),                   # TC-03
])

def test_parse_date_valid(value, expected):
    result = parse_date(value)
    if expected is None:
        assert result is None
    else:
        assert result == expected

@pytest.mark.parametrize("invalid_value", [
    ("19-04-2026"),                 # TC-04                 
    ("2026-13-01"),                 # TC-05
    ("2023-02-29"),                 # TC-06
    ("2026-04-31"),                 # TC-07
    ("1500-13-01"),                 # TC-08
    ("2026.04.19"),                 # TC-09
])  

def test_parse_date_invalid(invalid_value):
    with pytest.raises(ValueError):
        parse_date(invalid_value)