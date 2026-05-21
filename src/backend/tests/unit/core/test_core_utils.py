from __future__ import annotations

from datetime import datetime

from participium.core.utils import build_csv, utcnow


def test_utcnow_returns_datetime():
    result = utcnow()

    assert isinstance(result, datetime)


def test_utcnow_is_close_to_current_time():
    before = datetime.utcnow()
    result = utcnow()
    after = datetime.utcnow()

    assert before <= result <= after


def test_build_csv_with_empty_rows_returns_only_header():
    result = build_csv([], ["name", "age"])

    assert result == "name,age\r\n"


def test_build_csv_with_one_row():
    rows = [
        {"name": "Mario", "age": 30},
    ]

    result = build_csv(rows, ["name", "age"])

    assert result == "name,age\r\nMario,30\r\n"


def test_build_csv_with_multiple_rows():
    rows = [
        {"name": "Mario", "age": 30},
        {"name": "Luca", "age": 25},
    ]

    result = build_csv(rows, ["name", "age"])

    assert "name,age" in result
    assert "Mario,30" in result
    assert "Luca,25" in result


def test_build_csv_quotes_values_with_commas():
    rows = [
        {"name": "Mario, Rossi", "age": 30},
    ]

    result = build_csv(rows, ["name", "age"])

    assert '"Mario, Rossi",30' in result