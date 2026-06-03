from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.controllers.statistics_controller import StatisticsController


@pytest.fixture
def statistics_service():
    return MagicMock()


@pytest.fixture
def controller(statistics_service):
    return StatisticsController(statistics_service=statistics_service)


def test_public_statistics_uses_default_granularity(controller, statistics_service):
    statistics_service.public_statistics.return_value = {
        "total_reports": 5,
    }

    result = controller.public_statistics()

    assert result == {
        "total_reports": 5,
    }
    statistics_service.public_statistics.assert_called_once_with("day")


def test_public_statistics_delegates_custom_granularity(controller, statistics_service):
    statistics_service.public_statistics.return_value = {
        "total_reports": 12,
    }

    result = controller.public_statistics(granularity="month")

    assert result == {
        "total_reports": 12,
    }
    statistics_service.public_statistics.assert_called_once_with("month")