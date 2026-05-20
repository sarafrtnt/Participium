"""
E-02 — Auth endpoints
  E-02-a: POST /auth/register con payload completo → 201, user nel body
  E-02-b: POST /auth/register con campo mancante → 400
  E-02-c: POST /auth/register con email duplicata → 400
  E-02-d: GET /auth/verify/<valid_token> → 200, is_email_verified=True
  E-02-e: GET /auth/verify/<invalid_token> → 400
  E-02-f: GET /auth/verify/<expired_token> → 400
  E-02-g: POST /auth/login con credenziali corrette → 200, cookie di sessione impostato
  E-02-h: POST /auth/login con password sbagliata → 401
  E-02-i: POST /auth/login con email non verificata → 401
  E-02-j: POST /auth/logout (autenticato) → 200
  E-02-k: POST /auth/logout (non autenticato) → 401
"""
import pytest
 
from tests.e2e.helpers import _make_user, _make_token, login, register
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
class TestRegister:
    def test_register_success(self, client):
        """E-02-a: registrazione con payload completo → 201 e user nel body."""
        resp = register(client, username="newuser", email="newuser@example.com")
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["user"]["username"] == "newuser"
        assert data["user"]["role"] == "citizen"
 
    def test_register_exposes_verification_url(self, client):
        """E-02-a: con EXPOSE_VERIFICATION_LINKS=true la verification_url è presente."""
        resp = register(client, username="verifyuser", email="verifyuser@example.com")
        data = resp.get_json()
        assert "verification_url" in data
        assert "/auth/verify/" in data["verification_url"]
 
    def test_register_missing_field(self, client):
        """E-02-b: payload incompleto (manca password) → 400."""
        resp = client.post(
            f"{BASE}/auth/register",
            json={"username": "partial", "first_name": "X", "last_name": "Y", "email": "p@example.com"},
        )
        assert resp.status_code == 400
        assert "error" in resp.get_json()
 
    def test_register_duplicate_email(self, client, db):
        """E-02-c: email già presente nel DB → 400."""
        _make_user(db, username="existing", email="dupe@example.com")
        db.commit()
        resp = register(client, username="other", email="dupe@example.com")
        assert resp.status_code == 400
 
    def test_register_duplicate_username(self, client, db):
        """E-02-c variante: username già presente → 400."""
        _make_user(db, username="taken", email="taken@example.com")
        db.commit()
        resp = register(client, username="taken", email="fresh@example.com")
        assert resp.status_code == 400
 
 
class TestEmailVerification:
    def test_verify_valid_token(self, client, db):
        """E-02-d: token valido → 200, is_email_verified=True nel body."""
        user = _make_user(db, username="unverified", email="unv@example.com", is_email_verified=False)
        token = _make_token(db, user.id)
        db.commit()
 
        resp = client.get(f"{BASE}/auth/verify/{token.token}")
        assert resp.status_code == 200
        assert resp.get_json()["user"]["is_email_verified"] is True
 
    def test_verify_invalid_token(self, client):
        """E-02-e: token inesistente → 400."""
        resp = client.get(f"{BASE}/auth/verify/totally-invalid-token-xyz")
        assert resp.status_code == 400
 
    def test_verify_expired_token(self, client, db):
        """E-02-f: token scaduto → 400."""
        user = _make_user(db, username="expuser", email="exp@example.com", is_email_verified=False)
        token = _make_token(db, user.id, expired=True)
        db.commit()
 
        resp = client.get(f"{BASE}/auth/verify/{token.token}")
        assert resp.status_code == 400
 
    def test_verify_used_token(self, client, db):
        """E-02-e variante: token già usato → 400."""
        user = _make_user(db, username="usedtkn", email="used@example.com", is_email_verified=False)
        token = _make_token(db, user.id, used=True)
        db.commit()
 
        resp = client.get(f"{BASE}/auth/verify/{token.token}")
        assert resp.status_code == 400
 
 
class TestLogin:
    def test_login_success(self, client, db):
        """E-02-g: credenziali corrette → 200, message e user nel body."""
        _make_user(db, username="logme", email="logme@example.com", password="Pass1234!")
        db.commit()
 
        resp = login(client, "logme@example.com", "Pass1234!")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["message"] == "Logged in."
        assert data["user"]["email"] == "logme@example.com"
 
    def test_login_sets_session_cookie(self, client, db):
        """E-02-g: dopo login il cookie di sessione consente accesso a /users/me."""
        _make_user(db, username="cookieuser", email="cookie@example.com", password="Pass1234!")
        db.commit()
 
        login(client, "cookie@example.com", "Pass1234!")
        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 200
 
    def test_login_wrong_password(self, client, db):
        """E-02-h: password errata → 401."""
        _make_user(db, username="wrongpwd", email="wrong@example.com", password="Correct1!")
        db.commit()
 
        resp = login(client, "wrong@example.com", "WrongPassword!")
        assert resp.status_code == 401
 
    def test_login_unverified_email(self, client, db):
        """E-02-i: utente non verificato → 401."""
        _make_user(db, username="unver", email="unver@example.com", password="Pass1234!", is_email_verified=False)
        db.commit()
 
        resp = login(client, "unver@example.com", "Pass1234!")
        assert resp.status_code == 401
 
    def test_login_inactive_user(self, client, db):
        """E-02-h variante: utente disabilitato → 401."""
        _make_user(db, username="inactive", email="inactive@example.com", password="Pass1234!", is_active=False)
        db.commit()
 
        resp = login(client, "inactive@example.com", "Pass1234!")
        assert resp.status_code == 401
 
    def test_login_by_username(self, client, db):
        """E-02-g: login con username invece di email funziona correttamente."""
        _make_user(db, username="byusername", email="byusername@example.com", password="Pass1234!")
        db.commit()
 
        resp = login(client, "byusername", "Pass1234!")
        assert resp.status_code == 200
 
 
class TestLogout:
    def test_logout_authenticated(self, client, db):
        """E-02-j: utente autenticato fa logout → 200."""
        _make_user(db, username="logoutme", email="logoutme@example.com", password="Pass1234!")
        db.commit()
        login(client, "logoutme@example.com", "Pass1234!")
 
        resp = client.post(f"{BASE}/auth/logout")
        assert resp.status_code == 200
        assert resp.get_json()["message"] == "Logged out."
 
    def test_logout_clears_session(self, client, db):
        """E-02-j: dopo logout /users/me restituisce 401."""
        _make_user(db, username="clearme", email="clearme@example.com", password="Pass1234!")
        db.commit()
        login(client, "clearme@example.com", "Pass1234!")
        client.post(f"{BASE}/auth/logout")
 
        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 401
 
    def test_logout_unauthenticated(self, client):
        """E-02-k: logout senza sessione attiva → 200 (operazione idempotente)."""
        resp = client.post(f"{BASE}/auth/logout")
        assert resp.status_code == 200
        assert resp.get_json()["message"] == "Logged out."
 
 
class TestRegisterNoVerificationUrl:
    def test_register_hides_verification_url_when_disabled(self, client, app):
        """Copre api.py riga 124->126: con EXPOSE_VERIFICATION_LINKS=false
        la verification_url non viene inclusa nella risposta."""
        original = app.config["SETTINGS"].expose_verification_links
        app.config["SETTINGS"].expose_verification_links = False
        try:
            resp = client.post(
                f"{BASE}/auth/register",
                json={
                    "username": "nourl",
                    "first_name": "No",
                    "last_name": "Url",
                    "email": "nourl@example.com",
                    "password": "Password1!",
                },
            )
            assert resp.status_code == 201
            assert "verification_url" not in resp.get_json()
        finally:
            app.config["SETTINGS"].expose_verification_links = original