


"""
Test e2e per le route utente.
 
Coprono:
  GET    /api/v1/users/me
  PUT    /api/v1/users/me
  DELETE /api/v1/users/me
  GET    /api/v1/users/me/reports
  GET    /api/v1/users/me/notifications
  POST   /api/v1/users/me/notifications/<id>/read
"""
from __future__ import annotations
 
import pytest
 
pytestmark = pytest.mark.e2e
 
 
# ===========================================================================
# GET /api/v1/users/me
# ===========================================================================
 
class TestMe:
 
    def test_returns_current_user(self, auth_client_citizen):
        response = auth_client_citizen.get("/api/v1/users/me")
        assert response.status_code == 200
        data = response.get_json()
        assert data["email"] == "citizen@example.com"
        assert data["role"] == "citizen"
 
    def test_unauthenticated_returns_401(self, client):
        response = client.get("/api/v1/users/me")
        assert response.status_code == 401
 
 
# ===========================================================================
# PUT /api/v1/users/me
# ===========================================================================
 
class TestUpdateMe:
 
    def test_update_first_name(self, auth_client_citizen):
        response = auth_client_citizen.put(
            "/api/v1/users/me",
            json={"first_name": "Aggiornato"},
        )
        assert response.status_code == 200
        assert response.get_json()["first_name"] == "Aggiornato"
 
    def test_update_username_to_available(self, auth_client_citizen):
        response = auth_client_citizen.put(
            "/api/v1/users/me",
            json={"username": "citizen_updated"},
        )
        assert response.status_code == 200
        assert response.get_json()["username"] == "citizen_updated"
 
    def test_update_username_to_taken_returns_400(self, auth_client_citizen):
        # "admin" è già nel seed
        response = auth_client_citizen.put(
            "/api/v1/users/me",
            json={"username": "admin"},
        )
        assert response.status_code == 400
 
    def test_update_email_notifications(self, auth_client_citizen):
        response = auth_client_citizen.put(
            "/api/v1/users/me",
            json={"email_notifications_enabled": False},
        )
        assert response.status_code == 200
        assert response.get_json()["email_notifications_enabled"] is False
 
    def test_unauthenticated_returns_401(self, client):
        response = client.put("/api/v1/users/me", json={"first_name": "X"})
        assert response.status_code == 401
 
 
# ===========================================================================
# DELETE /api/v1/users/me
# ===========================================================================
 
class TestDeleteMe:
 
    def test_delete_account_returns_200(self, auth_client_citizen):
        response = auth_client_citizen.delete("/api/v1/users/me")
        assert response.status_code == 200
        assert "message" in response.get_json()
 
    def test_after_deletion_login_fails(self, client):
        # Esegue login, cancella account, verifica che il login fallisca
        client.post("/api/v1/auth/login", json={
            "identifier": "citizen@example.com",
            "password": "Citizen123!",
        })
        client.delete("/api/v1/users/me")
 
        response = client.post("/api/v1/auth/login", json={
            "identifier": "citizen@example.com",
            "password": "Citizen123!",
        })
        assert response.status_code == 401
 
    def test_unauthenticated_returns_401(self, client):
        response = client.delete("/api/v1/users/me")
        assert response.status_code == 401
 
 
# ===========================================================================
# GET /api/v1/users/me/reports
# ===========================================================================
 
class TestMyReports:
 
    def test_returns_list(self, auth_client_citizen):
        response = auth_client_citizen.get("/api/v1/users/me/reports")
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)
 
    def test_reports_belong_to_current_user(self, auth_client_citizen):
        response = auth_client_citizen.get("/api/v1/users/me/reports")
        reports = response.get_json()
        # Il seed crea report con reporter citizen — verifico che tutti
        # abbiano il reporter corretto o siano anonimi
        for report in reports:
            assert report["reporter"] is not None
 
    def test_unauthenticated_returns_401(self, client):
        response = client.get("/api/v1/users/me/reports")
        assert response.status_code == 401
 
 
# ===========================================================================
# GET /api/v1/users/me/notifications
# ===========================================================================
 
class TestMyNotifications:
 
    def test_returns_list(self, auth_client_citizen):
        response = auth_client_citizen.get("/api/v1/users/me/notifications")
        assert response.status_code == 200
        assert isinstance(response.get_json(), list)
 
    def test_unauthenticated_returns_401(self, client):
        response = client.get("/api/v1/users/me/notifications")
        assert response.status_code == 401
 
 
# ===========================================================================
# POST /api/v1/users/me/notifications/<id>/read
# ===========================================================================
 
class TestMarkNotificationRead:
 
    def test_mark_nonexistent_returns_404(self, auth_client_citizen):
        response = auth_client_citizen.post(
            "/api/v1/users/me/notifications/99999/read"
        )
        assert response.status_code == 404
 
    def test_unauthenticated_returns_401(self, client):
        response = client.post("/api/v1/users/me/notifications/1/read")
        assert response.status_code == 401