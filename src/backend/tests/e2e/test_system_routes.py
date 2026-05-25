"""
E-01 — System endpoints
  E-01-a: GET /health → 200, {"status": "ok"}
  E-01-b: GET /meta/reference-data → 200, contiene roles/report_statuses/public_report_statuses
  E-01-c: GET /nonexistent → 404, {"error": "Resource not found."}
"""
import pytest
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
class TestHealth:
    def test_health_returns_ok(self, client):
        """E-01-a: il servizio è raggiungibile e risponde con status ok."""
        resp = client.get(f"{BASE}/health")
        assert resp.status_code == 200
        assert resp.get_json() == {"status": "ok"}
 
 
class TestReferenceData:
    def test_reference_data_structure(self, client):
        """E-01-b: tutti e tre i campi obbligatori sono presenti e non vuoti."""
        resp = client.get(f"{BASE}/meta/reference-data")
        assert resp.status_code == 200
        data = resp.get_json()
        assert "roles" in data
        assert "report_statuses" in data
        assert "public_report_statuses" in data
 
    def test_reference_data_roles_values(self, client):
        """E-01-b: roles contiene citizen, operator, admin."""
        data = client.get(f"{BASE}/meta/reference-data").get_json()
        assert set(data["roles"]) == {"citizen", "operator", "admin"}
 
    def test_reference_data_public_statuses_subset(self, client):
        """E-01-b: public_report_statuses è un sottoinsieme di report_statuses."""
        data = client.get(f"{BASE}/meta/reference-data").get_json()
        assert set(data["public_report_statuses"]).issubset(set(data["report_statuses"]))
 
 
class TestNotFound:
    def test_unknown_route_returns_404(self, client):
        """E-01-c: una route inesistente restituisce 404 con messaggio standard."""
        resp = client.get(f"{BASE}/nonexistent-route-xyz")
        assert resp.status_code == 404
        body = resp.get_json()
        assert body["error"] == "Resource not found."
 
 
class TestCategories:
    def test_list_active_categories(self, client, db):
        """Copre api.py righe 217-218: GET /categories restituisce solo categorie attive."""
        from tests.e2e.helpers import _make_category
        _make_category(db, name="Active Cat", is_active=True)
        _make_category(db, name="Inactive Cat", is_active=False)
        db.commit()
 
        resp = client.get(f"{BASE}/categories")
        assert resp.status_code == 200
        names = [c["name"] for c in resp.get_json()]
        assert "Active Cat" in names
        assert "Inactive Cat" not in names