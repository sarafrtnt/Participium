"""
Test e2e per le route admin e le route di sistema.
 
Coprono:
  GET  /api/v1/health
  GET  /api/v1/meta/reference-data
  GET  /api/v1/categories
  GET  /api/v1/stats/public
  GET  /api/v1/admin/users
  POST /api/v1/admin/users
  PUT  /api/v1/admin/users/<id>
  GET  /api/v1/admin/categories
  POST /api/v1/admin/categories
  PUT  /api/v1/admin/categories/<id>
  GET  /api/v1/admin/stats
"""
from __future__ import annotations
 
import pytest
 
from tests.e2e.conftest import login_as
 
pytestmark = pytest.mark.e2e
 
 
# ===========================================================================
# Route di sistema (pubbliche)
# ===========================================================================
 
class TestSystemRoutes:
 
    def test_health_check(self, client):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.get_json()["status"] == "ok"
 
    def test_reference_data(self, client):
        response = client.get("/api/v1/meta/reference-data")
        assert response.status_code == 200
        data = response.get_json()
        assert "roles" in data
        assert "report_statuses" in data
        assert "public_report_statuses" in data
        assert "citizen" in data["roles"]
        assert "operator" in data["roles"]
        assert "admin" in data["roles"]
 
    def test_list_active_categories(self, client):
        response = client.get("/api/v1/categories")
        assert response.status_code == 200
        categories = response.get_json()
        assert isinstance(categories, list)
        assert len(categories) > 0
        for cat in categories:
            assert cat["is_active"] is True
 
    def test_public_stats(self, client):
        response = client.get("/api/v1/stats/public")
        assert response.status_code == 200
        data = response.get_json()
        assert "total_reports" in data
        assert "reports_by_category" in data
        assert "trends" in data
 
    def test_public_stats_granularity_week(self, client):
        assert client.get("/api/v1/stats/public?granularity=week").status_code == 200
 
    def test_public_stats_granularity_month(self, client):
        assert client.get("/api/v1/stats/public?granularity=month").status_code == 200
 
 
# ===========================================================================
# GET /api/v1/admin/users
# ===========================================================================
 
class TestAdminListUsers:
 
    def test_admin_can_list_users(self, auth_client_admin):
        response = auth_client_admin.get("/api/v1/admin/users")
        assert response.status_code == 200
        assert len(response.get_json()) > 0
 
    def test_operator_cannot_list_users(self, auth_client_operator):
        assert auth_client_operator.get("/api/v1/admin/users").status_code == 403
 
    def test_citizen_cannot_list_users(self, auth_client_citizen):
        assert auth_client_citizen.get("/api/v1/admin/users").status_code == 403
 
    def test_unauthenticated_returns_401(self, client):
        assert client.get("/api/v1/admin/users").status_code == 401
 
 
# ===========================================================================
# POST /api/v1/admin/users
# ===========================================================================
 
class TestAdminCreateUser:
 
    def test_admin_creates_operator(self, auth_client_admin):
        category_id = auth_client_admin.get("/api/v1/categories").get_json()[0]["id"]
        response = auth_client_admin.post("/api/v1/admin/users", json={
            "username": "newoperator",
            "first_name": "Nuovo",
            "last_name": "Operatore",
            "email": "newop@test.com",
            "password": "secret123",
            "role": "operator",
            "category_id": category_id,
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data["role"] == "operator"
        assert data["category_id"] == category_id
 
    def test_admin_creates_admin_user(self, auth_client_admin):
        response = auth_client_admin.post("/api/v1/admin/users", json={
            "username": "newadmin",
            "first_name": "Nuovo",
            "last_name": "Admin",
            "email": "newadmin@test.com",
            "password": "secret123",
            "role": "admin",
        })
        assert response.status_code == 201
        assert response.get_json()["role"] == "admin"
 
    def test_missing_fields_returns_400(self, auth_client_admin):
        response = auth_client_admin.post("/api/v1/admin/users", json={
            "username": "incomplete",
        })
        assert response.status_code == 400
 
    def test_duplicate_username_returns_400(self, auth_client_admin):
        response = auth_client_admin.post("/api/v1/admin/users", json={
            "username": "citizen",  # già nel seed
            "first_name": "X",
            "last_name": "Y",
            "email": "uniquex@test.com",
            "password": "secret123",
            "role": "citizen",
        })
        assert response.status_code == 400
 
    def test_operator_without_category_returns_400(self, auth_client_admin):
        response = auth_client_admin.post("/api/v1/admin/users", json={
            "username": "opnocat",
            "first_name": "X",
            "last_name": "Y",
            "email": "opnocat@test.com",
            "password": "secret123",
            "role": "operator",
        })
        assert response.status_code == 400
 
    def test_citizen_cannot_create_user(self, auth_client_citizen):
        response = auth_client_citizen.post("/api/v1/admin/users", json={
            "username": "x",
            "first_name": "X",
            "last_name": "Y",
            "email": "x@test.com",
            "password": "secret",
            "role": "citizen",
        })
        assert response.status_code == 403
 
 
# ===========================================================================
# PUT /api/v1/admin/users/<id>
# ===========================================================================
 
class TestAdminUpdateUser:
 
    def _get_citizen_id(self, client) -> int:
        users = client.get("/api/v1/admin/users").get_json()
        return next(u for u in users if u["role"] == "citizen")["id"]
 
    def test_admin_can_deactivate_user(self, auth_client_admin):
        user_id = self._get_citizen_id(auth_client_admin)
        response = auth_client_admin.put(
            f"/api/v1/admin/users/{user_id}",
            json={"is_active": False},
        )
        assert response.status_code == 200
        assert response.get_json()["is_active"] is False
 
    def test_admin_can_change_role(self, auth_client_admin):
        category_id = auth_client_admin.get("/api/v1/categories").get_json()[0]["id"]
        user_id = self._get_citizen_id(auth_client_admin)
        response = auth_client_admin.put(
            f"/api/v1/admin/users/{user_id}",
            json={"role": "operator", "category_id": category_id},
        )
        assert response.status_code == 200
        assert response.get_json()["role"] == "operator"
 
    def test_nonexistent_user_returns_404(self, auth_client_admin):
        response = auth_client_admin.put(
            "/api/v1/admin/users/99999",
            json={"first_name": "X"},
        )
        assert response.status_code == 404
 
    def test_citizen_cannot_update_user(self, client):
        # Login come admin per ottenere l'id, poi switch a citizen
        login_as(client, "admin@example.com", "Admin123!")
        user_id = self._get_citizen_id(client)
 
        login_as(client, "citizen@example.com", "Citizen123!")
        response = client.put(
            f"/api/v1/admin/users/{user_id}",
            json={"first_name": "X"},
        )
        assert response.status_code == 403
 
 
# ===========================================================================
# GET /api/v1/admin/categories
# ===========================================================================
 
class TestAdminListCategories:
 
    def test_admin_sees_all_categories(self, auth_client_admin):
        response = auth_client_admin.get("/api/v1/admin/categories")
        assert response.status_code == 200
        assert len(response.get_json()) > 0
 
    def test_citizen_cannot_list_admin_categories(self, auth_client_citizen):
        assert auth_client_citizen.get("/api/v1/admin/categories").status_code == 403
 
    def test_unauthenticated_returns_401(self, client):
        assert client.get("/api/v1/admin/categories").status_code == 401
 
 
# ===========================================================================
# POST /api/v1/admin/categories
# ===========================================================================
 
class TestAdminCreateCategory:
 
    def test_admin_can_create_category(self, auth_client_admin):
        response = auth_client_admin.post(
            "/api/v1/admin/categories",
            json={"name": "New Test Category"},
        )
        assert response.status_code == 201
        assert response.get_json()["name"] == "New Test Category"
        assert response.get_json()["is_active"] is True
 
    def test_duplicate_name_returns_400(self, auth_client_admin):
        auth_client_admin.post("/api/v1/admin/categories", json={"name": "Duplicate"})
        response = auth_client_admin.post(
            "/api/v1/admin/categories", json={"name": "Duplicate"}
        )
        assert response.status_code == 400
 
    def test_empty_name_returns_400(self, auth_client_admin):
        response = auth_client_admin.post(
            "/api/v1/admin/categories", json={"name": ""}
        )
        assert response.status_code == 400
 
    def test_citizen_cannot_create_category(self, auth_client_citizen):
        response = auth_client_citizen.post(
            "/api/v1/admin/categories", json={"name": "Unauthorized"}
        )
        assert response.status_code == 403
 
 
# ===========================================================================
# PUT /api/v1/admin/categories/<id>
# ===========================================================================
 
class TestAdminUpdateCategory:
 
    def _create_category(self, client, name: str) -> dict:
        return client.post(
            "/api/v1/admin/categories", json={"name": name}
        ).get_json()
 
    def test_admin_can_rename_category(self, auth_client_admin):
        cat = self._create_category(auth_client_admin, "To Rename")
        response = auth_client_admin.put(
            f"/api/v1/admin/categories/{cat['id']}",
            json={"name": "Renamed"},
        )
        assert response.status_code == 200
        assert response.get_json()["name"] == "Renamed"
 
    def test_admin_can_deactivate_category(self, auth_client_admin):
        cat = self._create_category(auth_client_admin, "To Deactivate")
        response = auth_client_admin.put(
            f"/api/v1/admin/categories/{cat['id']}",
            json={"is_active": False},
        )
        assert response.status_code == 200
        assert response.get_json()["is_active"] is False
 
    def test_nonexistent_category_returns_404(self, auth_client_admin):
        response = auth_client_admin.put(
            "/api/v1/admin/categories/99999", json={"name": "Ghost"}
        )
        assert response.status_code == 404
 
    def test_operator_cannot_update_category(self, client):
        # Login come admin per creare la categoria, poi switch a operator
        login_as(client, "admin@example.com", "Admin123!")
        cat = self._create_category(client, "Op Cannot Touch")
 
        login_as(client, "operator@example.com", "Operator123!")
        response = client.put(
            f"/api/v1/admin/categories/{cat['id']}",
            json={"name": "Hacked"},
        )
        assert response.status_code == 403
 
 
# ===========================================================================
# GET /api/v1/admin/stats
# ===========================================================================
 
class TestAdminStats:
 
    def test_admin_can_access_stats(self, auth_client_admin):
        response = auth_client_admin.get("/api/v1/admin/stats")
        assert response.status_code == 200
        data = response.get_json()
        assert "reports_by_status" in data
        assert "reports_by_type" in data
 
    def test_operator_cannot_access_admin_stats(self, auth_client_operator):
        assert auth_client_operator.get("/api/v1/admin/stats").status_code == 403
 
    def test_citizen_cannot_access_admin_stats(self, auth_client_citizen):
        assert auth_client_citizen.get("/api/v1/admin/stats").status_code == 403
 
    def test_unauthenticated_returns_401(self, client):
        assert client.get("/api/v1/admin/stats").status_code == 401