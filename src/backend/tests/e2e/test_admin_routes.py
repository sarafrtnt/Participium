"""
E-07 — Admin endpoints
"""
import pytest
 
from participium.models.enums import Role
from tests.e2e.helpers import _make_category, _make_user, login
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
def _login_admin(client, db, username, email, password="Pass1234!"):
    admin = _make_user(db, username=username, email=email, password=password, role=Role.ADMIN)
    db.commit()
    login(client, email, password)
    return admin
 
 
def _login_citizen(client, db, username, email, password="Pass1234!"):
    user = _make_user(db, username=username, email=email, password=password)
    db.commit()
    login(client, email, password)
    return user
 
 
class TestAdminUsers:
    def test_list_requires_admin_role(self, client, db):
        """E-07-a: citizen → 403."""
        _login_citizen(client, db, "cit_lu", "cit_lu@e.com")
        assert client.get(f"{BASE}/admin/users").status_code == 403
 
    def test_list_requires_login(self, client):
        """E-07-a non autenticato → 401."""
        assert client.get(f"{BASE}/admin/users").status_code == 401
 
    def test_list_returns_all_users(self, client, db):
        """E-07-b: admin vede tutti gli utenti nel sistema."""
        _make_user(db, username="u1_e07", email="u1_e07@e.com")
        _make_user(db, username="u2_e07", email="u2_e07@e.com")
        _login_admin(client, db, "adm_lu", "adm_lu@e.com")
 
        usernames = [u["username"] for u in client.get(f"{BASE}/admin/users").get_json()]
        assert "u1_e07" in usernames
        assert "u2_e07" in usernames
 
    def test_list_user_structure(self, client, db):
        """E-07-b: ogni utente ha i campi obbligatori."""
        _login_admin(client, db, "adm_str", "adm_str@e.com")
 
        users = client.get(f"{BASE}/admin/users").get_json()
        assert len(users) >= 1
        for field in ["id", "username", "email", "role", "is_active"]:
            assert field in users[0], f"Campo mancante: {field}"
 
 
class TestCreateAdminUser:
    def test_create_citizen_success(self, client, db):
        """E-07-c: admin crea un citizen → 201."""
        _login_admin(client, db, "adm_cc", "adm_cc@e.com")
 
        resp = client.post(f"{BASE}/admin/users", json={
            "username": "new_citizen", "first_name": "New", "last_name": "Citizen",
            "email": "new_citizen@e.com", "password": "Pass1234!", "role": "citizen",
        })
        assert resp.status_code == 201
        assert resp.get_json()["role"] == "citizen"
 
    def test_create_operator_with_category(self, client, db):
        """E-07-c: admin crea un operator con categoria → 201."""
        cat = _make_category(db)
        _login_admin(client, db, "adm_co", "adm_co@e.com")
 
        resp = client.post(f"{BASE}/admin/users", json={
            "username": "new_op", "first_name": "New", "last_name": "Op",
            "email": "new_op@e.com", "password": "Pass1234!", "role": "operator",
            "category_id": cat.id,
        })
        assert resp.status_code == 201
        assert resp.get_json()["role"] == "operator"
 
    def test_create_missing_fields_returns_400(self, client, db):
        """E-07-d: payload incompleto → 400."""
        _login_admin(client, db, "adm_mf", "adm_mf@e.com")
 
        resp = client.post(f"{BASE}/admin/users", json={"username": "incomplete", "role": "citizen"})
        assert resp.status_code == 400
 
    def test_create_duplicate_username_returns_400(self, client, db):
        """E-07-d variante: username già esistente → 400."""
        _make_user(db, username="existing_e07", email="existing_e07@e.com")
        _login_admin(client, db, "adm_dup", "adm_dup@e.com")
 
        resp = client.post(f"{BASE}/admin/users", json={
            "username": "existing_e07", "first_name": "X", "last_name": "Y",
            "email": "fresh_e07@e.com", "password": "Pass1234!", "role": "citizen",
        })
        assert resp.status_code == 400
 
    def test_create_requires_admin(self, client, db):
        """E-07-a POST users: non admin → 403."""
        _login_citizen(client, db, "cit_cu", "cit_cu@e.com")
        resp = client.post(f"{BASE}/admin/users", json={"username": "x", "role": "citizen"})
        assert resp.status_code == 403
 
 
class TestUpdateAdminUser:
    def test_update_role_and_category(self, client, db):
        """E-07-e: promozione citizen → operator con categoria → 200."""
        cat = _make_category(db)
        target = _make_user(db, username="promote_me", email="promote_me@e.com")
        db.commit()
        _login_admin(client, db, "adm_upd", "adm_upd@e.com")
 
        resp = client.put(f"{BASE}/admin/users/{target.id}", json={"role": "operator", "category_id": cat.id})
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["role"] == "operator"
        assert data["category_id"] == cat.id
 
    def test_update_is_active(self, client, db):
        """E-07-e: disabilitazione account → is_active=False."""
        target = _make_user(db, username="disable_me", email="disable_me@e.com")
        db.commit()
        _login_admin(client, db, "adm_dis", "adm_dis@e.com")
 
        resp = client.put(f"{BASE}/admin/users/{target.id}", json={"is_active": False})
        assert resp.status_code == 200
        assert resp.get_json()["is_active"] is False
 
    def test_update_nonexistent_user_returns_404(self, client, db):
        """E-07-e variante: utente inesistente → 404."""
        _login_admin(client, db, "adm_404u", "adm_404u@e.com")
        assert client.put(f"{BASE}/admin/users/99999", json={"is_active": True}).status_code == 404
 
    def test_update_requires_admin(self, client, db):
        """E-07-a PUT users: citizen → 403."""
        target = _make_user(db, username="target_upd", email="target_upd@e.com")
        db.commit()
        _login_citizen(client, db, "cit_pu", "cit_pu@e.com")
        assert client.put(f"{BASE}/admin/users/{target.id}", json={"is_active": False}).status_code == 403
 
 
class TestAdminCategories:
    def test_list_includes_inactive(self, client, db):
        """E-07-f: admin vede anche le categorie inattive."""
        _make_category(db, name="Active Cat", is_active=True)
        _make_category(db, name="Inactive Cat", is_active=False)
        db.commit()
        _login_admin(client, db, "adm_cat", "adm_cat@e.com")
 
        names = [c["name"] for c in client.get(f"{BASE}/admin/categories").get_json()]
        assert "Active Cat" in names
        assert "Inactive Cat" in names
 
    def test_list_requires_admin(self, client, db):
        """E-07-a categories: citizen → 403."""
        _login_citizen(client, db, "cit_gc", "cit_gc@e.com")
        assert client.get(f"{BASE}/admin/categories").status_code == 403
 
 
class TestCreateCategory:
    def test_create_category_success(self, client, db):
        """E-07-g: admin crea una categoria → 201."""
        _login_admin(client, db, "adm_ccat", "adm_ccat@e.com")
 
        resp = client.post(f"{BASE}/admin/categories", json={"name": "New Category E07"})
        assert resp.status_code == 201
        assert resp.get_json()["name"] == "New Category E07"
        assert resp.get_json()["is_active"] is True
 
    def test_create_duplicate_name_returns_400(self, client, db):
        """E-07-h: nome già esistente → 400."""
        _make_category(db, name="Existing Cat E07")
        db.commit()
        _login_admin(client, db, "adm_dcat", "adm_dcat@e.com")
 
        resp = client.post(f"{BASE}/admin/categories", json={"name": "Existing Cat E07"})
        assert resp.status_code == 400
 
    def test_create_empty_name_returns_400(self, client, db):
        """E-07-g variante: nome vuoto → 400."""
        _login_admin(client, db, "adm_ecat", "adm_ecat@e.com")
        assert client.post(f"{BASE}/admin/categories", json={"name": "  "}).status_code == 400
 
    def test_create_requires_admin(self, client, db):
        """E-07-a POST categories: citizen → 403."""
        _login_citizen(client, db, "cit_cc", "cit_cc@e.com")
        assert client.post(f"{BASE}/admin/categories", json={"name": "Unauthorized"}).status_code == 403
 
 
class TestUpdateCategory:
    def test_update_name(self, client, db):
        """E-07-i: aggiornamento nome → 200."""
        cat = _make_category(db, name="Old Name E07")
        db.commit()
        _login_admin(client, db, "adm_ucat", "adm_ucat@e.com")
 
        resp = client.put(f"{BASE}/admin/categories/{cat.id}", json={"name": "New Name E07"})
        assert resp.status_code == 200
        assert resp.get_json()["name"] == "New Name E07"
 
    def test_deactivate_category(self, client, db):
        """E-07-i: is_active=False disattiva la categoria."""
        cat = _make_category(db, name="To Deactivate E07")
        db.commit()
        _login_admin(client, db, "adm_deact", "adm_deact@e.com")
 
        resp = client.put(f"{BASE}/admin/categories/{cat.id}", json={"is_active": False})
        assert resp.status_code == 200
        assert resp.get_json()["is_active"] is False
 
    def test_update_nonexistent_category_returns_404(self, client, db):
        """E-07-i variante: categoria inesistente → 404."""
        _login_admin(client, db, "adm_404c", "adm_404c@e.com")
        assert client.put(f"{BASE}/admin/categories/99999", json={"name": "Ghost"}).status_code == 404
 
    def test_update_requires_admin(self, client, db):
        """E-07-a PUT categories: citizen → 403."""
        cat = _make_category(db, name="Protected Cat E07")
        db.commit()
        _login_citizen(client, db, "cit_uc", "cit_uc@e.com")
        assert client.put(f"{BASE}/admin/categories/{cat.id}", json={"name": "Hack"}).status_code == 403
 
 
class TestAdminStats:
    def test_stats_returns_expected_keys(self, client, db):
        """E-07-j: tutte le chiavi attese sono presenti nella risposta."""
        _login_admin(client, db, "adm_stats", "adm_stats@e.com")
 
        resp = client.get(f"{BASE}/admin/stats")
        assert resp.status_code == 200
        data = resp.get_json()
        for key in [
            "reports_by_status", "reports_by_type", "reports_by_type_and_status",
            "reports_by_reporter", "reports_by_reporter_and_type",
            "reports_by_reporter_type_and_status", "top_1_percent_by_type", "top_5_percent_by_type",
        ]:
            assert key in data, f"Chiave mancante: {key}"
 
    def test_stats_requires_admin(self, client, db):
        """E-07-a stats: citizen → 403."""
        _login_citizen(client, db, "cit_st", "cit_st@e.com")
        assert client.get(f"{BASE}/admin/stats").status_code == 403
 
    def test_stats_values_are_dicts(self, client, db):
        """E-07-j: i valori aggregati sono dizionari."""
        _login_admin(client, db, "adm_stv", "adm_stv@e.com")
 
        data = client.get(f"{BASE}/admin/stats").get_json()
        for key in ["reports_by_status", "reports_by_type", "top_1_percent_by_type"]:
            assert isinstance(data[key], dict), f"{key} dovrebbe essere un dict"