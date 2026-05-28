from __future__ import annotations

from datetime import datetime
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from participium.services.statistics_service import StatisticsService


def make_report(
    *,
    category: str = "Roads",
    status: str = "OPEN",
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


def make_reporter(
    *,
    username: str,
    user_id: int,
):
    return SimpleNamespace(
        username=username,
        id=user_id,
    )


@pytest.fixture
def repository():
    return MagicMock()


@pytest.fixture
def service(repository):
    return StatisticsService(report_repository=repository)


class TestPublicStatistics:
    def test_public_statistics_returns_expected_data(self, service, repository):
        reports = [
            make_report(category="Roads"),
            make_report(category="Roads"),
            make_report(category="Lighting"),
        ]
        repository.list_reports.return_value = reports

        result = service.public_statistics()

        assert result == {
            "reports_by_category": {
                "Roads": 2,
                "Lighting": 1,
            },
            "trends": {
                "2026-01-01": 3,
            },
            "total_reports": 3,
        }
        repository.list_reports.assert_called_once_with(public_only=True)

    def test_public_statistics_uses_custom_granularity(self, service, repository):
        reports = [
            make_report(created_at=datetime(2026, 1, 1)),
            make_report(created_at=datetime(2026, 1, 15)),
            make_report(created_at=datetime(2026, 2, 1)),
        ]
        repository.list_reports.return_value = reports

        result = service.public_statistics(granularity="month")

        assert result["trends"] == {
            "2026-01": 2,
            "2026-02": 1,
        }
        repository.list_reports.assert_called_once_with(public_only=True)

    def test_public_statistics_empty_reports(self, service, repository):
        repository.list_reports.return_value = []

        result = service.public_statistics()

        assert result == {
            "reports_by_category": {},
            "trends": {},
            "total_reports": 0,
        }
        repository.list_reports.assert_called_once_with(public_only=True)


class TestAdminStatistics:
    def test_admin_statistics_returns_all_breakdowns(self, service, repository):
        reporter_1 = make_reporter(username="alice", user_id=1)
        reporter_2 = make_reporter(username="bob", user_id=2)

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
        assert result["reports_by_reporter_and_type"] == {
            "alice (1) | Roads": 2,
            "bob (2) | Lighting": 1,
        }
        assert result["reports_by_reporter_type_and_status"] == {
            "alice (1) | Roads | OPEN": 1,
            "alice (1) | Roads | CLOSED": 1,
            "bob (2) | Lighting | OPEN": 1,
        }
        assert result["top_1_percent_by_type"] == {
            "Roads": 2,
        }
        assert result["top_5_percent_by_type"] == {
            "Roads": 2,
        }

        repository.list_all.assert_called_once_with()

    def test_admin_statistics_empty_reports(self, service, repository):
        repository.list_all.return_value = []

        result = service.admin_statistics()

        assert result == {
            "reports_by_status": {},
            "reports_by_type": {},
            "reports_by_type_and_status": {},
            "reports_by_reporter": {},
            "reports_by_reporter_and_type": {},
            "reports_by_reporter_type_and_status": {},
            "top_1_percent_by_type": {},
            "top_5_percent_by_type": {},
        }
        repository.list_all.assert_called_once_with()


class TestAggregateTrends:
    @pytest.mark.parametrize(
        ("granularity", "expected"),
        [
            ("day", {"2026-01-01": 1}),
            ("month", {"2026-01": 1}),
            ("week", {"2026-W01": 1}),
            ("unknown", {"2026-01-01": 1}),
        ],
    )
    def test_aggregate_trends_by_granularity(
        self,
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

    def test_aggregate_trends_sorts_keys(self, service):
        reports = [
            make_report(created_at=datetime(2026, 1, 3)),
            make_report(created_at=datetime(2026, 1, 1)),
            make_report(created_at=datetime(2026, 1, 2)),
        ]

        result = service._aggregate_trends(reports, "day")

        assert list(result.keys()) == [
            "2026-01-01",
            "2026-01-02",
            "2026-01-03",
        ]


class TestTopPercentBreakdown:
    def test_top_percent_breakdown_empty_reports(self, service):
        result = service._top_percent_breakdown([], 1)

        assert result == {}

    def test_top_percent_breakdown_returns_category_counts_for_top_reporters(
        self,
        service,
    ):
        reporter_1 = make_reporter(username="alice", user_id=1)
        reporter_2 = make_reporter(username="bob", user_id=2)

        reports = [
            make_report(category="Roads", reporter=reporter_1),
            make_report(category="Roads", reporter=reporter_1),
            make_report(category="Lighting", reporter=reporter_2),
        ]

        result = service._top_percent_breakdown(reports, 50)

        assert result == {
            "Roads": 2,
        }

    def test_top_percent_breakdown_with_deleted_reporter(self, service):
        reports = [
            make_report(category="Roads", reporter=None),
            make_report(category="Lighting", reporter=None),
        ]

        result = service._top_percent_breakdown(reports, 100)

        assert result == {
            "Roads": 1,
            "Lighting": 1,
        }


class TestReporterLabel:
    def test_reporter_label_with_deleted_user(self, service):
        report = make_report(reporter=None)

        result = service._reporter_label(report)

        assert result == "Deleted Citizen"

    def test_reporter_label_with_existing_user(self, service):
        reporter = make_reporter(username="alice", user_id=10)
        report = make_report(reporter=reporter)

        result = service._reporter_label(report)

        assert result == "alice (10)"