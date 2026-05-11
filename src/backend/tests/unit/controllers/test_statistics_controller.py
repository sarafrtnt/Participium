import pytest
from unittest.mock import MagicMock
from participium.controllers.statistics_controller import StatisticsController

# Fixture

@pytest.fixture
def mock_statistics_service():
    """Crea un mock del servizio statistiche."""
    return MagicMock()

@pytest.fixture
def controller(mock_statistics_service):
    """Istanzia lo StatisticsController iniettando il mock."""
    return StatisticsController(statistics_service=mock_statistics_service)


# Test: Statistics Methods
class TestStatisticsController:

    def test_public_statistics_default(self, controller, mock_statistics_service):
        """Verifica la chiamata con il parametro di default (day)."""
        # Setup
        mock_statistics_service.public_statistics.return_value = {"total_reports": 5}
        
        # Act
        result = controller.public_statistics()
        
        # Assert
        assert result == {"total_reports": 5}
        mock_statistics_service.public_statistics.assert_called_once_with("day")

    def test_public_statistics_custom_granularity(self, controller, mock_statistics_service):
        """Verifica che la granularità passata venga inoltrata al servizio."""
        # Act
        controller.public_statistics(granularity="month")
        
        # Assert
        mock_statistics_service.public_statistics.assert_called_once_with("month")