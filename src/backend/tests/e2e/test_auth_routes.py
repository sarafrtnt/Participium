import pytest

from tests.e2e.helpers import _make_token, _make_user, login, register

BASE = "/api/v1"

pytestmark = pytest.mark.e2e


class TestRegister:

    def test_register_success(self, client):
        resp = register(client, username="newuser", email="newuser@example.com")
        assert resp.status_code == 201
        data = resp.get_json()
        assert data["user"]["username"] == "newuser"
        assert data["user"]["role"] == "citizen"

    def test_register_exposes_verification_url(self, client):
        resp = register(
            client, username="verifyuser", email="verifyuser@example.com"
        )
        data = resp.get_json()
        assert "verification_url" in data
        assert "/auth/verify/" in data["verification_url"]

    def test_register_missing_field(self, client):
        resp = client.post(
            f"{BASE}/auth/register",
            json={
                "username": "partial",
                "first_name": "X",
                "last_name": "Y",
                "email": "p@example.com",
            },
        )
        assert resp.status_code == 400
        assert "error" in resp.get_json()

    def test_register_duplicate_email(self, client, db):
        _make_user(db, username="existing", email="dupe@example.com")
        db.commit()
        resp = register(client, username="other", email="dupe@example.com")
        assert resp.status_code == 400

    def test_register_duplicate_username(self, client, db):
        _make_user(db, username="taken", email="taken@example.com")
        db.commit()
        resp = register(client, username="taken", email="fresh@example.com")
        assert resp.status_code == 400


class TestEmailVerification:

    def test_verify_valid_token(self, client, db):
        user = _make_user(
            db, username="unverified", email="unv@example.com", is_email_verified=False
        )
        token = _make_token(db, user.id)
        db.commit()

        resp = client.get(f"{BASE}/auth/verify/{token.token}")
        assert resp.status_code == 200
        assert resp.get_json()["user"]["is_email_verified"] is True

    def test_verify_invalid_token(self, client):
        resp = client.get(f"{BASE}/auth/verify/totally-invalid-token-xyz")
        assert resp.status_code == 400

    def test_verify_expired_token(self, client, db):
        user = _make_user(
            db, username="expuser", email="exp@example.com", is_email_verified=False
        )
        token = _make_token(db, user.id, expired=True)
        db.commit()

        resp = client.get(f"{BASE}/auth/verify/{token.token}")
        assert resp.status_code == 400

    def test_verify_used_token(self, client, db):
        user = _make_user(
            db, username="usedtkn", email="used@example.com", is_email_verified=False
        )
        token = _make_token(db, user.id, used=True)
        db.commit()

        resp = client.get(f"{BASE}/auth/verify/{token.token}")
        assert resp.status_code == 400


class TestLogin:

    def test_login_success(self, client, db):
        _make_user(
            db, username="logme", email="logme@example.com", password="Pass1234!"
        )
        db.commit()

        resp = login(client, "logme@example.com", "Pass1234!")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["message"] == "Logged in."
        assert data["user"]["email"] == "logme@example.com"

    def test_login_sets_session_cookie(self, client, db):
        _make_user(
            db,
            username="cookieuser",
            email="cookie@example.com",
            password="Pass1234!",
        )
        db.commit()

        login(client, "cookie@example.com", "Pass1234!")
        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 200

    def test_login_wrong_password(self, client, db):
        _make_user(
            db, username="wrongpwd", email="wrong@example.com", password="Correct1!"
        )
        db.commit()

        resp = login(client, "wrong@example.com", "WrongPassword!")
        assert resp.status_code == 401

    def test_login_unverified_email(self, client, db):
        _make_user(
            db,
            username="unver",
            email="unver@example.com",
            password="Pass1234!",
            is_email_verified=False,
        )
        db.commit()

        resp = login(client, "unver@example.com", "Pass1234!")
        assert resp.status_code == 401

    def test_login_inactive_user(self, client, db):
        _make_user(
            db,
            username="inactive",
            email="inactive@example.com",
            password="Pass1234!",
            is_active=False,
        )
        db.commit()

        resp = login(client, "inactive@example.com", "Pass1234!")
        assert resp.status_code == 401

    def test_login_by_username(self, client, db):
        _make_user(
            db,
            username="byusername",
            email="byusername@example.com",
            password="Pass1234!",
        )
        db.commit()

        resp = login(client, "byusername", "Pass1234!")
        assert resp.status_code == 200


class TestLogout:

    def test_logout_authenticated(self, client, db):
        _make_user(
            db,
            username="logoutme",
            email="logoutme@example.com",
            password="Pass1234!",
        )
        db.commit()
        login(client, "logoutme@example.com", "Pass1234!")

        resp = client.post(f"{BASE}/auth/logout")
        assert resp.status_code == 200
        assert resp.get_json()["message"] == "Logged out."

    def test_logout_clears_session(self, client, db):
        _make_user(
            db, username="clearme", email="clearme@example.com", password="Pass1234!"
        )
        db.commit()
        login(client, "clearme@example.com", "Pass1234!")
        client.post(f"{BASE}/auth/logout")

        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 401

    def test_logout_unauthenticated(self, client):
        resp = client.post(f"{BASE}/auth/logout")
        assert resp.status_code == 200
        assert resp.get_json()["message"] == "Logged out."


class TestRegisterNoVerificationUrl:

    def test_register_hides_verification_url_when_disabled(self, client, app):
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