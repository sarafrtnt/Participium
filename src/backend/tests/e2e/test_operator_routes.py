
"""
Test e2e per le route operator.
 
Coprono:
  GET  /api/v1/operator/reports/pending
  GET  /api/v1/operator/reports/assigned
  POST /api/v1/operator/reports/<id>/assign
  POST /api/v1/operator/reports/<id>/status
 
Note sul seed:
  - L'operatore del seed (operator@example.com) è assegnato alla categoria
    "Roads and Urban Furniture". I report creati nei test DEVONO usare
    questa categoria, altrimenti l'operatore riceve 403 (categoria errata).
  - La funzione _get_operator_category_id() recupera l'id corretto
    leggendo la categoria dell'operatore dalla sua risposta /users/me.
"""
from __future__ import annotations
 
import io
 
import pytest
 
from tests.e2e.conftest import login_as
 
pytestmark = pytest.mark.e2e
 
 
# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
 
def _get_operator_category_id(client) -> int:
    """
    Recupera la categoria dell'operatore del seed leggendola dal profilo.
    Questo garantisce che i report creati appartengano alla categoria
    che l'operatore gestisce, evitando 403 per categoria errata.
    """
    login_as(client, "operator@example.com", "Operator123!")
    me = client.get("/api/v1/users/me").get_json()
    return me["category_id"]
 
 
def _create_pending_report(client, category_id: int) -> dict:
    """
    Crea un report PENDING_APPROVAL usando il client fornito
    (deve essere già autenticato come citizen).
    """
    response = client.post(
        "/api/v1/reports",
        data={
            "title": "Operator Test Report",
            "description": "Needs operator attention.",
            "category_id": str(category_id),
            "latitude": "45.07",
            "longitude": "7.68",
            "photos": (io.BytesIO(b"fake-image"), "photo.jpg"),
        },
        content_type="multipart/form-data",
    )
    assert response.status_code == 201, (
        f"Creazione report fallita: {response.get_json()}"
    )
    return response.get_json()
 
 
# ===========================================================================
# GET /api/v1/operator/reports/pending
# ===========================================================================
 
class TestPendingReports:
 
    def test_operator_can_list_pending(self, auth_client_operator):
        response = auth_client_operator.get("/api/v1/operator/reports/pending")
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)
 
    def test_admin_can_list_pending(self, auth_client_admin):
        response = auth_client_admin.get("/api/v1/operator/reports/pending")
        assert response.status_code == 200
 
    def test_citizen_cannot_list_pending(self, auth_client_citizen):
        response = auth_client_citizen.get("/api/v1/operator/reports/pending")
        assert response.status_code == 403
 
    def test_unauthenticated_returns_401(self, client):
        response = client.get("/api/v1/operator/reports/pending")
        assert response.status_code == 401
 
    def test_pending_reports_have_correct_status(self, auth_client_operator):
        reports = auth_client_operator.get(
            "/api/v1/operator/reports/pending"
        ).get_json()
        for report in reports:
            assert report["status"] == "Pending Approval"
 
 
# ===========================================================================
# GET /api/v1/operator/reports/assigned
# ===========================================================================
 
class TestAssignedReports:
 
    def test_operator_can_list_assigned(self, auth_client_operator):
        response = auth_client_operator.get("/api/v1/operator/reports/assigned")
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)
 
    def test_admin_can_list_assigned(self, auth_client_admin):
        response = auth_client_admin.get("/api/v1/operator/reports/assigned")
        assert response.status_code == 200
 
    def test_citizen_cannot_list_assigned(self, auth_client_citizen):
        response = auth_client_citizen.get("/api/v1/operator/reports/assigned")
        assert response.status_code == 403
 
    def test_assigned_reports_include_unread_count(self, auth_client_operator):
        reports = auth_client_operator.get(
            "/api/v1/operator/reports/assigned"
        ).get_json()
        for report in reports:
            assert "unread_message_count" in report
 
 
# ===========================================================================
# POST /api/v1/operator/reports/<id>/assign
# ===========================================================================
 
class TestAssignReport:
 
    def _setup_pending_report(self, client) -> int:
        """
        Crea un report pending nella categoria dell'operatore.
        Restituisce il report_id con il client autenticato come operator.
        """
        category_id = _get_operator_category_id(client)
 
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
 
        login_as(client, "operator@example.com", "Operator123!")
        return report["id"]
 
    def test_operator_can_assign_pending_report(self, client):
        report_id = self._setup_pending_report(client)
        response = client.post(f"/api/v1/operator/reports/{report_id}/assign")
        assert response.status_code == 200
        assert response.get_json()["status"] == "Assigned"
 
    def test_admin_can_assign_pending_report(self, client):
        category_id = _get_operator_category_id(client)
 
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
 
        login_as(client, "admin@example.com", "Admin123!")
        response = client.post(
            f"/api/v1/operator/reports/{report['id']}/assign"
        )
        assert response.status_code == 200
 
    def test_citizen_cannot_assign(self, client):
        category_id = _get_operator_category_id(client)
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
        response = client.post(
            f"/api/v1/operator/reports/{report['id']}/assign"
        )
        assert response.status_code == 403
 
    def test_assign_nonexistent_report_returns_404(self, auth_client_operator):
        response = auth_client_operator.post(
            "/api/v1/operator/reports/99999/assign"
        )
        assert response.status_code == 404
 
    def test_cannot_assign_already_assigned_report(self, client):
        report_id = self._setup_pending_report(client)
        client.post(f"/api/v1/operator/reports/{report_id}/assign")
        # Secondo assign sullo stesso report
        response = client.post(f"/api/v1/operator/reports/{report_id}/assign")
        assert response.status_code == 400
 
 
# ===========================================================================
# POST /api/v1/operator/reports/<id>/status
# ===========================================================================
 
class TestUpdateStatus:
 
    def _assigned_report_id(self, client) -> int:
        """
        Crea un report nella categoria dell'operatore,
        lo porta allo stato ASSIGNED e restituisce il report_id
        con il client autenticato come operator.
        """
        category_id = _get_operator_category_id(client)
 
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
        report_id = report["id"]
 
        login_as(client, "operator@example.com", "Operator123!")
        client.post(f"/api/v1/operator/reports/{report_id}/assign")
        return report_id
 
    def test_operator_can_move_to_in_progress(self, client):
        report_id = self._assigned_report_id(client)
        response = client.post(
            f"/api/v1/operator/reports/{report_id}/status",
            json={"status": "In Progress"},
        )
        assert response.status_code == 200
        assert response.get_json()["status"] == "In Progress"
 
    def test_operator_can_resolve(self, client):
        report_id = self._assigned_report_id(client)
        response = client.post(
            f"/api/v1/operator/reports/{report_id}/status",
            json={"status": "Resolved"},
        )
        assert response.status_code == 200
        assert response.get_json()["status"] == "Resolved"
 
    def test_rejection_requires_note(self, client):
        category_id = _get_operator_category_id(client)
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
 
        login_as(client, "operator@example.com", "Operator123!")
        response = client.post(
            f"/api/v1/operator/reports/{report['id']}/status",
            json={"status": "Rejected"},
        )
        assert response.status_code == 400
 
    def test_rejection_with_note_succeeds(self, client):
        category_id = _get_operator_category_id(client)
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
 
        login_as(client, "operator@example.com", "Operator123!")
        response = client.post(
            f"/api/v1/operator/reports/{report['id']}/status",
            json={"status": "Rejected", "note": "Non valido."},
        )
        assert response.status_code == 200
        assert response.get_json()["status"] == "Rejected"
 
    def test_invalid_status_value_returns_400(self, client):
        report_id = self._assigned_report_id(client)
        response = client.post(
            f"/api/v1/operator/reports/{report_id}/status",
            json={"status": "INVALID"},
        )
        assert response.status_code == 400
 
    def test_invalid_transition_returns_400(self, client):
        # Da ASSIGNED non si può tornare a PENDING_APPROVAL
        report_id = self._assigned_report_id(client)
        response = client.post(
            f"/api/v1/operator/reports/{report_id}/status",
            json={"status": "Pending Approval"},
        )
        assert response.status_code == 400
 
    def test_citizen_cannot_update_status(self, client):
        category_id = _get_operator_category_id(client)
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_pending_report(client, category_id)
        response = client.post(
            f"/api/v1/operator/reports/{report['id']}/status",
            json={"status": "Resolved"},
        )
        assert response.status_code == 403
 
    def test_unauthenticated_returns_401(self, client):
        response = client.post(
            "/api/v1/operator/reports/1/status",
            json={"status": "Resolved"},
        )
        assert response.status_code == 401