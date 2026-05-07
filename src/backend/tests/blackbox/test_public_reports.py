from __future__ import annotations
import pytest
from datetime import datetime
from participium.services.report_service import ReportService
from participium.models.enums import ReportStatus
from participium.core.exceptions import ValidationError

@pytest.fixture
def service(mocker):
    """Inizializza il ReportService con mock per tutte le dipendenze."""
    return ReportService(
        session=mocker.Mock(),
        report_repository=mocker.Mock(),
        category_repository=mocker.Mock(),
        storage_service=mocker.Mock(),
        notification_service=mocker.Mock()
    )

@pytest.fixture
def mock_reports_list(mocker):
    """Crea una lista di mock report per i test di successo."""
    r1 = mocker.Mock()
    r1.is_anonymous = False
    r1.category_id = 1
    r1.status = ReportStatus.ASSIGNED
    r1.created_at = datetime(2026, 1, 20)
    
    r2 = mocker.Mock()
    r2.is_anonymous = True
    r2.reporter = None
    r2.created_at = datetime(2026, 1, 10)
    
    return [r1, r2]

# TEST COMBINAZIONI (EC)

def test_TC6_1_global_search(service, mock_reports_list, mocker):
    """EC1, EC6, EC10, EC9, EC4: ricerca globale valida."""
    mocker.patch.object(service.report_repository, 'list_reports', return_value=mock_reports_list)
    
    result = service.list_public_reports(
        date_from=datetime(2026, 1, 1),
        date_to=datetime(2026, 1, 31)
    )
    assert len(result) == 2

def test_TC6_2_filtered_search(service, mock_reports_list, mocker):
    """EC1, EC5, EC10, EC8, EC4: ricerca filtrata per categoria e stato."""
    filtered_list = [r for r in mock_reports_list if r.category_id == 1 and r.status == ReportStatus.ASSIGNED]
    mocker.patch.object(service.report_repository, 'list_reports', return_value=filtered_list)
    
    result = service.list_public_reports(category_id=1, status=ReportStatus.ASSIGNED, sort="asc")
    assert len(result) == 1

def test_TC6_3_date_inverted(service):
    """EC2: date invertite solleva ValidationError."""
    with pytest.raises(ValidationError):
        service.list_public_reports(
            date_from=datetime(2026, 12, 31),
            date_to=datetime(2026, 1, 1)
        )

def test_TC6_4_privacy_check(service, mock_reports_list, mocker):
    """EC1, EC6, EC10, EC3: verifica protezione anonimato (FR-09)."""
    mocker.patch.object(service.report_repository, 'list_reports', return_value=mock_reports_list)
    
    result = service.list_public_reports()
    anon_report = next(r for r in result if r.is_anonymous)
    assert anon_report.reporter is None

def test_TC6_5_no_match(service, mocker):
    """EC1, EC7, EC10: nessun match ritorna lista vuota."""
    mocker.patch.object(service.report_repository, 'list_reports', return_value=[])
    
    result = service.list_public_reports(category_id=999)
    assert result == []

def test_TC6_6_invalid_category(service):
    """EC11: category_id negativo solleva ValidationError."""
    with pytest.raises(ValidationError):
        service.list_public_reports(category_id=-5)

def test_TC6_7_invalid_status(service):
    """EC12: status non conforme solleva ValidationError."""
    with pytest.raises(ValidationError):
        service.list_public_reports(status="INVALID_STATUS")

def test_TC6_8_invalid_date_type(service):
    """EC13: tipo data errato solleva ValidationError."""
    with pytest.raises(ValidationError):
        service.list_public_reports(date_from="2026-01-01")

def test_TC6_9_invalid_sort(service):
    """EC14: valore sort non supportato solleva ValidationError."""
    with pytest.raises(ValidationError):
        service.list_public_reports(sort="random")

# TEST BOUNDARY

@pytest.mark.parametrize("d_from, d_to, expected_exc", [
    (datetime(2026, 5, 1), datetime(2026, 5, 1), None),
    (datetime(2026, 5, 1, 10, 0, 1), datetime(2026, 5, 1, 10, 0, 0), ValidationError)
])
def test_boundary_dates(service, mocker, d_from, d_to, expected_exc):
    mocker.patch.object(service.report_repository, 'list_reports', return_value=[])
    if expected_exc:
        with pytest.raises(expected_exc):
            service.list_public_reports(date_from=d_from, date_to=d_to)
    else:
        assert service.list_public_reports(date_from=d_from, date_to=d_to) is not None

@pytest.mark.parametrize("cat_id, expected_exc", [
    (1, None),
    (0, ValidationError),
    (-1, ValidationError),
])
def test_boundary_category_id(service, mocker, cat_id, expected_exc):
    mocker.patch.object(service.report_repository, 'list_reports', return_value=[])
    if expected_exc:
        with pytest.raises(expected_exc):
            service.list_public_reports(category_id=cat_id)
    else:
        assert service.list_public_reports(category_id=cat_id) is not None

@pytest.mark.parametrize("sort_val, expected_exc", [
    ("desc", None),
    ("DESC", ValidationError),
    ("des", ValidationError)
])
def test_boundary_sort(service, mocker, sort_val, expected_exc):
    mocker.patch.object(service.report_repository, 'list_reports', return_value=[])
    if expected_exc:
        with pytest.raises(expected_exc):
            service.list_public_reports(sort=sort_val)
    else:
        assert service.list_public_reports(sort=sort_val) is not None