from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from participium.services.statistics_service import StatisticsService


def make_report(
    *,
    category="Roads",
    status="OPEN",
    reporter=None,
    created_at=None,
):
    if created_at is None:
        created_at = datetime(2026, 1, 1)

    return SimpleNamespace(
        category=SimpleNamespace(name=category),
        status=SimpleNamespace(value=status),
        reporter=reporter,
        created_at=created_at,
    )


@pytest.fixture
def repository():
    return Mock()


@pytest.fixture
def service(repository):
    return StatisticsService(repository)


def test_public_statistics_returns_expected_data(service, repository):
    reports = [
        make_report(category="Roads"),
        make_report(category="Roads"),
        make_report(category="Lighting"),
    ]

    repository.list_reports.return_value = reports

    result = service.public_statistics()

    repository.list_reports.assert_called_once_with(public_only=True)

    assert result["reports_by_category"] == {
        "Roads": 2,
        "Lighting": 1,
    }

    assert result["total_reports"] == 3

    assert result["trends"] == {
        "2026-01-01": 3,
    }


@pytest.mark.parametrize(
    ("granularity", "expected"),
    [
        ("day", {"2026-01-01": 1}),
        ("month", {"2026-01": 1}),
        ("week", {"2026-W01": 1}),
    ],
)
def test_aggregate_trends_by_granularity(
    service,
    granularity,
    expected,
):
    reports = [
        make_report(
            created_at=datetime(2026, 1, 1),
        )
    ]

    result = service._aggregate_trends(reports, granularity)

    assert result == expected


def test_admin_statistics_returns_all_breakdowns(
    service,
    repository,
):
    reporter_1 = SimpleNamespace(username="alice", id=1)
    reporter_2 = SimpleNamespace(username="bob", id=2)

    reports = [
        make_report(
            category="Roads",
            status="OPEN",
            reporter=reporter_1,
        ),
        make_report(
            category="Roads",
            status="CLOSED",
            reporter=reporter_1,
        ),
        make_report(
            category="Lighting",
            status="OPEN",
            reporter=reporter_2,
        ),
    ]

    repository.list_all.return_value = reports

    result = service.admin_statistics()

    assert result["reports_by_status"] == {
        "OPEN": 2,
        "CLOSED": 1,
    }

    assert result["reports_by_type"] == {
        "Roads": 2,
        "Lighting": 1,
    }

    assert result["reports_by_type_and_status"] == {
        "Roads | OPEN": 1,
        "Roads | CLOSED": 1,
        "Lighting | OPEN": 1,
    }

    assert result["reports_by_reporter"] == {
        "alice (1)": 2,
        "bob (2)": 1,
    }


def test_reporter_label_with_deleted_user(service):
    report = make_report(reporter=None)

    result = service._reporter_label(report)

    assert result == "Deleted Citizen"


def test_reporter_label_with_existing_user(service):
    reporter = SimpleNamespace(username="alice", id=10)

    report = make_report(reporter=reporter)

    result = service._reporter_label(report)

    assert result == "alice (10)"


def test_top_percent_breakdown_empty_reports(service):
    result = service._top_percent_breakdown([], 1)

    assert result == {}


def test_top_percent_breakdown_returns_category_counts(service):
    reporter_1 = SimpleNamespace(username="alice", id=1)
    reporter_2 = SimpleNamespace(username="bob", id=2)

    reports = [
        make_report(category="Roads", reporter=reporter_1),
        make_report(category="Roads", reporter=reporter_1),
        make_report(category="Lighting", reporter=reporter_2),
    ]

    result = service._top_percent_breakdown(reports, 50)

    assert result == {
        "Roads": 2,
    }