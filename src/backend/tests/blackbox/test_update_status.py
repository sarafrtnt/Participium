from __future__ import annotations
import pytest
from participium.services.report_service import ReportService
from participium.models.user import User
from participium.models.enums import Role, ReportStatus
from participium.core.exceptions import ValidationError, AuthorizationError, NotFoundError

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
def mock_report(mocker):
    """Crea un mock di un Report in stato PENDING_APPROVAL."""
    report = mocker.Mock()
    report.id = 101
    report.status = ReportStatus.PENDING_APPROVAL
    return report

# TEST COMBINAZIONI (EC) 

def test_TC5_1_success(service, mock_report, mocker):
    """EC1, EC3, EC5, EC8: Cambio stato valido da parte di un operatore."""
    user = User(role=Role.OPERATOR)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report) # Necessario se update_status usa get_report
    
    result = service.update_status(101, user, ReportStatus.ASSIGNED, "In carico")
    assert result is not None

def test_TC5_2_unauthorized_citizen(service, mock_report, mocker):
    """EC2, EC8: Un cittadino non può aggiornare gli stati (AuthorizationError)."""
    user = User(role=Role.CITIZEN)
    # Mockiamo comunque il report per dimostrare che il blocco avviene sul ruolo
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    
    with pytest.raises(AuthorizationError):
        service.update_status(101, user, ReportStatus.ASSIGNED)

def test_TC5_3_rejected_no_note(service, mock_report, mocker):
    """EC1, EC7, EC8: Il rifiuto richiede obbligatoriamente una nota (ValidationError)."""
    user = User(role=Role.OPERATOR)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    with pytest.raises(ValidationError):
        service.update_status(101, user, ReportStatus.REJECTED, note=None)

def test_TC5_4_transition_denied(service, mocker):
    """EC1, EC4, EC8: Transizione negata (es. da RESOLVED a ASSIGNED)."""
    user = User(role=Role.OPERATOR)
    # Prepariamo un report che è già RESOLVED (Stato terminale)
    resolved_report = mocker.Mock(id=102, status=ReportStatus.RESOLVED)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=resolved_report)
    mocker.patch.object(service, 'get_report', return_value=resolved_report)
    
    with pytest.raises(ValidationError):
        service.update_status(102, user, ReportStatus.ASSIGNED)

def test_TC5_5_report_not_found(service, mocker):
    """EC1, EC9: Report inesistente solleva NotFoundError."""
    user = User(role=Role.OPERATOR)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=None)
    
    with pytest.raises(NotFoundError):
        service.update_status(999, user, ReportStatus.ASSIGNED)

# TEST BOUNDARY

@pytest.mark.parametrize("role, expected_exc", [
    (Role.OPERATOR, None),               # TCB5-1
    (Role.ADMIN, None),                  # TCB5-2
    (Role.CITIZEN, AuthorizationError)   # TCB5-3
])
def test_boundary_roles(service, mock_report, mocker, role, expected_exc):
    user = User(role=role)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    if expected_exc:
        with pytest.raises(expected_exc):
            service.update_status(101, user, ReportStatus.ASSIGNED)
    else:
        assert service.update_status(101, user, ReportStatus.ASSIGNED) is not None

@pytest.mark.parametrize("note, expected_exc", [
    ("A", None),            # TCB5-4
    ("", ValidationError),  # TCB5-5
    (" ", ValidationError)  # TCB5-6
])
def test_boundary_rejected_note(service, mock_report, mocker, note, expected_exc):
    user = User(role=Role.OPERATOR)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    if expected_exc:
        with pytest.raises(expected_exc):
            service.update_status(101, user, ReportStatus.REJECTED, note=note)
    else:
        assert service.update_status(101, user, ReportStatus.REJECTED, note=note) is not None

@pytest.mark.parametrize("report_id, expected_exc", [
    (1, None),            # TCB5-7 (Min valid ID)
    (0, NotFoundError),   # TCB5-8 (Invalid ID)
])
def test_boundary_report_id(service, mock_report, mocker, report_id, expected_exc):
    user = User(role=Role.OPERATOR)
    # Se ID è 1, il mock ritorna il report, se 0 ritorna None
    mocker.patch.object(service.report_repository, 'get_by_id', 
                        return_value=mock_report if report_id == 1 else None)
    
    if expected_exc:
        with pytest.raises(expected_exc):
            service.update_status(report_id, user, ReportStatus.ASSIGNED)
    else:
        assert service.update_status(report_id, user, ReportStatus.ASSIGNED) is not None