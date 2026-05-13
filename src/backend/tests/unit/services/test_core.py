from __future__ import annotations

from participium.core.exceptions import DomainError
from participium.core.utils import utcnow, parse_date, build_csv
from participium.core.security import generate_token
from datetime import datetime

import pytest

#test core.security

def test_generate_token_returns_string() -> None:
    token = generate_token()

    assert isinstance(token, str)
    assert len(token) > 0

#test core.exceptions
def test_domain_error_overrides_status_code() -> None:
    error = DomainError(
        "Custom error",
        status_code=403,
    )

    assert error.status_code == 403
    assert str(error) == "Custom error"


#test core.utils
def test_utcnow_returns_datetime() -> None:
    result = utcnow()

    assert isinstance(result, datetime)

def test_parse_date_returns_none_for_empty_values() -> None:
    assert parse_date(None) is None
    assert parse_date("") is None

def test_parse_date_parses_isoformat() -> None:
    result = parse_date("2024-01-01T12:00:00")

    assert result.year == 2024

def test_parse_date_raises_value_error_for_invalid_dates() -> None:
    with pytest.raises(ValueError):
        parse_date("not-a-date")

def test_build_csv_returns_csv_string() -> None:
    rows = [
        {"name": "Eleonora", "age": 24},
        {"name": "Luca", "age": 25},
    ]

    result = build_csv(
        rows,
        fieldnames=["name", "age"],
    )

    assert "name,age" in result
    assert "Eleonora,24" in result
    assert "Luca,25" in result

