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
    """Crea un mock di un Report in stato PENDING_APPROVAL coerente con i vincoli del service."""
    report = mocker.Mock()
    report.id = 101
    report.status = ReportStatus.PENDING_APPROVAL
    report.category_id = 1
    report.reporter = mocker.Mock()
    report.followers = []
    return report

#  TEST DERIVATI DALLE COMBINAZIONI EC 

def test_TC5_1_success_assignment(service, mock_report, mocker):
    """
    EC1, EC8, EC3, EC5: successo cambio stato standard.
    """
    user = User(role=Role.ADMIN) 
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    result = service.update_status(101, user, ReportStatus.ASSIGNED, "In carico")
    assert result is not None
    assert mock_report.status == ReportStatus.ASSIGNED

def test_TC5_2_success_rejection(service, mock_report, mocker):
    """
    EC1, EC8, EC3, EC6: successo rifiuto con nota valida.
    """
    user = User(role=Role.OPERATOR, category_id=1) # Categoria uguale a quella del report
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    result = service.update_status(101, user, ReportStatus.REJECTED, "Documentazione insufficiente")
    assert result is not None
    assert mock_report.status == ReportStatus.REJECTED
    assert mock_report.rejection_reason == "Documentazione insufficiente"

def test_TC5_3_error_rejection_no_note(service, mock_report, mocker):
    """EC1, EC8, EC3, EC7: errore rifiuto senza nota obbligatoria."""
    user = User(role=Role.OPERATOR, category_id=1)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    with pytest.raises(ValidationError):
        service.update_status(101, user, ReportStatus.REJECTED, None)

def test_TC5_4_error_transition_denied(service, mocker):
    """EC1, EC8, EC4: errore transizione negata dalla macchina a stati."""
    user = User(role=Role.OPERATOR, category_id=1)
    resolved_report = mocker.Mock(id=102, status=ReportStatus.RESOLVED, category_id=1)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=resolved_report)
    mocker.patch.object(service, 'get_report', return_value=resolved_report)
    
    with pytest.raises(ValidationError):
        service.update_status(102, user, ReportStatus.ASSIGNED, "Reset")

def test_TC5_5_error_unauthorized_role(service, mock_report, mocker):
    """
    EC2, EC8: errore utente Citizen.
    COPRE IL RAMO: 'if operator.role != Role.OPERATOR' (riga 338).
    """
    user = User(role=Role.CITIZEN)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    
    with pytest.raises(AuthorizationError):
        service.update_status(101, user, ReportStatus.ASSIGNED, "Errore")

def test_TC5_6_error_report_not_found(service, mocker):
    """EC1, EC9: errore report inesistente."""
    user = User(role=Role.OPERATOR)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=None)
    
    with pytest.raises(NotFoundError):
        service.update_status(999, user, ReportStatus.ASSIGNED, "Test")

#  TEST EXTRA PER BRANCH COVERAGE COMPLETA 

def test_TC5_7_error_wrong_category(service, mock_report, mocker):
    """
    EC1, EC8, EC3: errore categoria operatore non corrispondente.
    COPRE IL RAMO: 'if operator.category_id != report.category_id' (riga 340).
    """
    user = User(role=Role.OPERATOR, category_id=99) # Categoria 99 != Report Categoria 1
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    
    with pytest.raises(AuthorizationError):
        service.update_status(101, user, ReportStatus.ASSIGNED)

#  TEST BOUNDARY (Limiti Nota e ID) 

@pytest.mark.parametrize("note, expected_exc", [
    ("A", None),            # TCB5-4: lunghezza minima 1
    ("", ValidationError),  # TCB5-5: vuota
    (" ", ValidationError)  # TCB5-6: solo spazi (bug)
])
def test_boundary_rejected_note(service, mock_report, mocker, note, expected_exc):
    user = User(role=Role.OPERATOR, category_id=1)
    mocker.patch.object(service.report_repository, 'get_by_id', return_value=mock_report)
    mocker.patch.object(service, 'get_report', return_value=mock_report)
    
    if expected_exc:
        with pytest.raises(expected_exc):
            service.update_status(101, user, ReportStatus.REJECTED, note=note)
    else:
        assert service.update_status(101, user, ReportStatus.REJECTED, note=note) is not None

@pytest.mark.parametrize("report_id, expected_exc", [
    (1, None),            # TCB5-7: ID minimo
    (0, NotFoundError),   # TCB5-8: ID zero
])
def test_boundary_report_id(service, mock_report, mocker, report_id, expected_exc):
    user = User(role=Role.OPERATOR, category_id=1)
    mocker.patch.object(service.report_repository, 'get_by_id', 
                        return_value=mock_report if report_id == 1 else None)
    
    if expected_exc:
        with pytest.raises(expected_exc):
            service.update_status(report_id, user, ReportStatus.ASSIGNED)
    else:
        assert service.update_status(report_id, user, ReportStatus.ASSIGNED) is not None