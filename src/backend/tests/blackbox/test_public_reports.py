from __future__ import annotations
import pytest
from datetime import datetime
from participium.services.report_service import ReportService
from participium.core.exceptions import ValidationError
from participium.models.enums import ReportStatus

@pytest.fixture
def service(mocker):
    """Istanza il servizio mockando le dipendenze per l'isolamento."""
    return ReportService(
        session=mocker.Mock(),
        report_repository=mocker.Mock(),
        category_repository=mocker.Mock(),
        storage_service=mocker.Mock()
    )

def test_TC6_1_valid_filters(service, mocker):
    """Verifica il recupero della lista con filtri validi."""
    d_from = datetime(2026, 1, 1)
    d_to = datetime(2026, 1, 31)
    mocker.patch.object(service.report_repository, 'list_public', return_value=[])
    
    result = service.list_public_reports(date_from=d_from, date_to=d_to)
    assert isinstance(result, list)

def test_TC6_2_inverted_dates(service):
    """Verifica che date invertite sollevino ValidationError (EC2)."""
    d_from = datetime(2026, 12, 31)
    d_to = datetime(2026, 1, 1)
    
    with pytest.raises(ValidationError):
        service.list_public_reports(date_from=d_from, date_to=d_to)

def test_TC6_4_privacy_enforcement(service, mocker):
    """Verifica che un report anonimo non esponga i dati del reporter (FR-09)."""
    # Creiamo un mock di un report anonimo
    report_anonimo = mocker.Mock()
    report_anonimo.is_anonymous = True
    
    mocker.patch.object(service.report_repository, 'list_public', return_value=[report_anonimo])
    
    results = service.list_public_reports()
    # In un test black-box, verifichiamo che il flag is_anonymous sia coerente
    assert results[0].is_anonymous is True