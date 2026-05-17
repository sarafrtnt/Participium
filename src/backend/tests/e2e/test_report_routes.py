"""
Test e2e per le route dei report.
 
Coprono:
  GET    /api/v1/reports
  GET    /api/v1/reports/export
  POST   /api/v1/reports
  GET    /api/v1/reports/<id>
  POST   /api/v1/reports/<id>/follow
  DELETE /api/v1/reports/<id>/follow
  GET    /api/v1/reports/<id>/messages
  POST   /api/v1/reports/<id>/messages
 
Note:
  - Tutti i test usano il singolo client condiviso (vedi conftest).
  - _create_report allega il file photos come tupla dentro data{}.
  - I test follow/unfollow verificano lo stato con una GET separata
    dopo l'operazione, evitando problemi di cache della sessione SQLAlchemy
    nella stessa request del follow.
  - L'operatore del seed gestisce "Roads and Urban Furniture": i report
    creati nei test devono usare quella categoria quando serve l'operatore.
"""
from __future__ import annotations
 
import io
 
import pytest
 
from tests.e2e.conftest import login_as
 
pytestmark = pytest.mark.e2e
 
 
# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
 
def _create_report(client, category_id: int):
    """Crea un report con foto simulata nella categoria indicata."""
    return client.post(
        "/api/v1/reports",
        data={
            "title": "Test Report",
            "description": "Test description for the report.",
            "category_id": str(category_id),
            "latitude": "45.07",
            "longitude": "7.68",
            "is_anonymous": "false",
            "photos": (io.BytesIO(b"fake-image-bytes"), "photo.jpg"),
        },
        content_type="multipart/form-data",
    )
 
 
def _get_category_id(client) -> int:
    """Prima categoria attiva disponibile."""
    return client.get("/api/v1/categories").get_json()[0]["id"]
 
 
def _public_report_id(client) -> int:
    """Id del primo report pubblico (dal seed)."""
    reports = client.get("/api/v1/reports").get_json()
    assert len(reports) > 0, "Il seed deve creare almeno un report pubblico"
    return reports[0]["id"]
 
 
def _get_report(client, report_id: int) -> dict:
    """Legge il dettaglio di un report in una nuova request."""
    return client.get(f"/api/v1/reports/{report_id}").get_json()
 
 
# ===========================================================================
# GET /api/v1/reports
# ===========================================================================
 
class TestListReports:
 
    def test_returns_list_unauthenticated(self, client):
        response = client.get("/api/v1/reports")
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)
 
    def test_only_public_statuses_returned(self, client):
        public_statuses = {"Assigned", "In Progress", "Suspended", "Resolved"}
        for report in client.get("/api/v1/reports").get_json():
            assert report["status"] in public_statuses
 
    def test_filter_by_category(self, client):
        category_id = _get_category_id(client)
        reports = client.get(
            f"/api/v1/reports?category_id={category_id}"
        ).get_json()
        assert isinstance(reports, list)
        for report in reports:
            assert report["category"]["id"] == category_id
 
    def test_filter_by_invalid_status_returns_400(self, client):
        assert client.get("/api/v1/reports?status=INVALID_STATUS").status_code == 400
 
    def test_sort_asc(self, client):
        assert client.get("/api/v1/reports?sort=asc").status_code == 200
 
    def test_sort_desc(self, client):
        assert client.get("/api/v1/reports?sort=desc").status_code == 200
 
 
# ===========================================================================
# GET /api/v1/reports/export
# ===========================================================================
 
class TestExportReports:
 
    def test_returns_csv_content_type(self, client):
        response = client.get("/api/v1/reports/export")
        assert response.status_code == 200
        assert "text/csv" in response.content_type
 
    def test_csv_has_headers(self, client):
        content = client.get("/api/v1/reports/export").data.decode("utf-8")
        assert "id" in content
        assert "title" in content
        assert "status" in content
 
 
# ===========================================================================
# POST /api/v1/reports
# ===========================================================================
 
class TestCreateReport:
 
    def test_citizen_can_create_report(self, auth_client_citizen):
        category_id = _get_category_id(auth_client_citizen)
        response = _create_report(auth_client_citizen, category_id)
        assert response.status_code == 201
        data = response.get_json()
        assert data["title"] == "Test Report"
        assert data["status"] == "Pending Approval"
 
    def test_unauthenticated_returns_401(self, client):
        category_id = _get_category_id(client)
        assert _create_report(client, category_id).status_code == 401
 
    def test_operator_cannot_create_report(self, auth_client_operator):
        category_id = _get_category_id(auth_client_operator)
        assert _create_report(auth_client_operator, category_id).status_code == 403
 
    def test_admin_cannot_create_report(self, auth_client_admin):
        category_id = _get_category_id(auth_client_admin)
        assert _create_report(auth_client_admin, category_id).status_code == 403
 
    def test_missing_photo_returns_400(self, auth_client_citizen):
        category_id = _get_category_id(auth_client_citizen)
        response = auth_client_citizen.post(
            "/api/v1/reports",
            data={
                "title": "No photo",
                "description": "Missing photo.",
                "category_id": str(category_id),
                "latitude": "45.07",
                "longitude": "7.68",
            },
            content_type="multipart/form-data",
        )
        assert response.status_code == 400
 
    def test_missing_title_returns_400(self, auth_client_citizen):
        category_id = _get_category_id(auth_client_citizen)
        response = auth_client_citizen.post(
            "/api/v1/reports",
            data={
                "description": "No title.",
                "category_id": str(category_id),
                "latitude": "45.07",
                "longitude": "7.68",
                "photos": (io.BytesIO(b"fake"), "photo.jpg"),
            },
            content_type="multipart/form-data",
        )
        assert response.status_code == 400
 
    def test_invalid_category_returns_400(self, auth_client_citizen):
        response = auth_client_citizen.post(
            "/api/v1/reports",
            data={
                "title": "Bad cat",
                "description": "Bad category.",
                "category_id": "99999",
                "latitude": "45.07",
                "longitude": "7.68",
                "photos": (io.BytesIO(b"fake"), "photo.jpg"),
            },
            content_type="multipart/form-data",
        )
        assert response.status_code == 400
 
 
# ===========================================================================
# GET /api/v1/reports/<id>
# ===========================================================================
 
class TestReportDetail:
 
    def test_public_report_accessible_unauthenticated(self, client):
        report_id = _public_report_id(client)
        response = client.get(f"/api/v1/reports/{report_id}")
        assert response.status_code == 200
        data = response.get_json()
        assert "status_history" in data
        assert "can_access_messages" in data
 
    def test_pending_report_not_accessible_unauthenticated(self, auth_client_citizen):
        """Crea un report pending, poi verifica che non sia accessibile senza auth."""
        category_id = _get_category_id(auth_client_citizen)
        created = _create_report(auth_client_citizen, category_id).get_json()
        report_id = created["id"]
 
        # Logout: il client diventa anonimo
        auth_client_citizen.post("/api/v1/auth/logout")
        assert auth_client_citizen.get(
            f"/api/v1/reports/{report_id}"
        ).status_code == 403
 
    def test_nonexistent_report_returns_404(self, client):
        assert client.get("/api/v1/reports/99999").status_code == 404
 
 
# ===========================================================================
# POST/DELETE /api/v1/reports/<id>/follow
# ===========================================================================
 
def _get_operator_category_id(client) -> int:
    """Categoria dell'operatore del seed (Roads and Urban Furniture)."""
    login_as(client, "operator@example.com", "Operator123!")
    cat_id = client.get("/api/v1/users/me").get_json()["category_id"]
    client.post("/api/v1/auth/logout")
    return cat_id
 
 
def _make_report_public(client, report_id: int) -> None:
    """
    Porta un report allo stato RESOLVED (pubblico) tramite il flusso
    operator: assign → resolved. Il client deve essere già autenticato
    come operator al termine di questa funzione.
    """
    login_as(client, "operator@example.com", "Operator123!")
    client.post(f"/api/v1/operator/reports/{report_id}/assign")
    client.post(
        f"/api/v1/operator/reports/{report_id}/status",
        json={"status": "Resolved"},
    )
 
 
class TestFollowUnfollow:

    def _get_operator_category_id(self, client) -> int:
        """Categoria assegnata all'operator del seed."""
        login_as(client, "operator@example.com", "Operator123!")
        cat_id = client.get("/api/v1/users/me").get_json()["category_id"]
        client.post("/api/v1/auth/logout")
        return cat_id

    def _create_and_publish_report(self, client) -> int:
        # 1. Recupera la categoria dell'operator PRIMA di fare login come citizen
        category_id = self._get_operator_category_id(client)

        # 2. Login come citizen e crea il report nella categoria giusta
        login_as(client, "citizen@example.com", "Citizen123!")
        report = _create_report(client, category_id).get_json()
        report_id = report["id"]

        # 3. Login come operator e assegna — ora la categoria corrisponde
        login_as(client, "operator@example.com", "Operator123!")
        assign_resp = client.post(f"/api/v1/operator/reports/{report_id}/assign")
        assert assign_resp.status_code == 200, (
            f"Assign fallito: {assign_resp.get_json()}"
        )

        # 4. Torna come citizen per i test di follow
        login_as(client, "citizen@example.com", "Citizen123!")
        return report_id

    def test_citizen_can_follow(self, client):
        report_id = self._create_and_publish_report(client)

        response = client.post(f"/api/v1/reports/{report_id}/follow")
        assert response.status_code == 200

    # nuova request pulita
        login_as(client, "citizen@example.com", "Citizen123!")

        detail = client.get(f"/api/v1/reports/{report_id}").get_json()

        assert detail["is_followed_by_current_user"] is True
        assert detail["followers_count"] == 1


    def test_citizen_can_unfollow(self, client):
        report_id = self._create_and_publish_report(client)

    # Follow
        follow_response = client.post(
            f"/api/v1/reports/{report_id}/follow"
        )

        assert follow_response.status_code == 200

    # Unfollow
        response = client.delete(
            f"/api/v1/reports/{report_id}/follow"
        )

        assert response.status_code == 200

    def test_follow_requires_authentication(self, client):
        report_id = _public_report_id(client)
        assert client.post(f"/api/v1/reports/{report_id}/follow").status_code == 401

    def test_operator_cannot_follow(self, client):
        report_id = _public_report_id(client)
        login_as(client, "operator@example.com", "Operator123!")
        assert client.post(f"/api/v1/reports/{report_id}/follow").status_code == 403
 
# ===========================================================================
# GET/POST /api/v1/reports/<id>/messages
# ===========================================================================
 
class TestMessages:
 
    def _create_pending_report(self, client) -> int:
        """Crea un report pending e restituisce il suo id."""
        category_id = _get_category_id(client)
        response = _create_report(client, category_id)
        assert response.status_code == 201, response.get_json()
        return response.get_json()["id"]
 
    def test_citizen_can_list_own_report_messages(self, auth_client_citizen):
        report_id = self._create_pending_report(auth_client_citizen)
        response = auth_client_citizen.get(f"/api/v1/reports/{report_id}/messages")
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)
 
    def test_unauthenticated_cannot_list_messages(self, auth_client_citizen):
        report_id = self._create_pending_report(auth_client_citizen)
        auth_client_citizen.post("/api/v1/auth/logout")
        assert auth_client_citizen.get(
            f"/api/v1/reports/{report_id}/messages"
        ).status_code == 401
 
    def test_citizen_cannot_send_first_message(self, auth_client_citizen):
        """Nessun operatore ha interagito: nessun recipient disponibile."""
        report_id = self._create_pending_report(auth_client_citizen)
        response = auth_client_citizen.post(
            f"/api/v1/reports/{report_id}/messages",
            json={"body": "Hello operator"},
        )
        assert response.status_code == 400
 
    def test_unauthenticated_cannot_send_message(self, auth_client_citizen):
        report_id = self._create_pending_report(auth_client_citizen)
        auth_client_citizen.post("/api/v1/auth/logout")
        response = auth_client_citizen.post(
            f"/api/v1/reports/{report_id}/messages",
            json={"body": "Hello"},
        )
        assert response.status_code == 401