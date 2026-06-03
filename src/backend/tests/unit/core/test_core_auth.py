from __future__ import annotations

from participium.core.auth import current_user, login_required, login_user, logout_user, roles_required 
from participium.models.enums import Role
from participium.models.user import User
from participium.core.exceptions import AuthenticationError, AuthorizationError 
from flask import Flask, g, session

import pytest

@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test-secret-key"

    @app.route("/login")
    def fake_login():
        return "login"

    app.add_url_rule(
        "/fake-login",
        endpoint="web.login",
        view_func=fake_login,
    )

    return app


@pytest.fixture
def user():
    return User(
        id=1,
        username="mario",
        first_name="Mario",
        last_name="Rossi",
        email="mario@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
    )


def test_current_user_returns_none(app) -> None:
    with app.app_context():
        assert current_user() is None

def test_current_user_returns_user(app, user) -> None:
    with app.app_context():
        g.current_user = user

        assert current_user() == user

def test_login_user_stores_user_id(app, user) -> None:
    with app.test_request_context():
        login_user(user)

        assert session["user_id"] == user.id

def test_logout_user_removes_user_id(app) -> None:
    with app.test_request_context():
        session["user_id"] = 10

        logout_user()

        assert "user_id" not in session

def protected_view():
    return "OK"


def test_login_required_api_requires_authentication(app) -> None:
    wrapped = login_required(protected_view)

    with app.test_request_context("/api/test"):
        with pytest.raises(AuthenticationError):
            wrapped()


def test_login_required_redirects_web_requests(app) -> None:
    wrapped = login_required(protected_view)

    with app.test_request_context("/dashboard"):
        response = wrapped()

        assert response.status_code == 302

def test_login_required_calls_view_when_authenticated(app, user) -> None:
    wrapped = login_required(protected_view)

    with app.test_request_context("/dashboard"):
        g.current_user = user

        result = wrapped()

        assert result == "OK"

def test_roles_required_requires_authentication(app) -> None:

    @roles_required(Role.ADMIN)
    def protected():
        return "OK"

    with app.test_request_context():
        with pytest.raises(AuthenticationError):
            protected()

def test_roles_required_rejects_wrong_role(app, user) -> None:

    @roles_required(Role.ADMIN)
    def protected():
        return "OK"

    with app.test_request_context():
        g.current_user = user

        with pytest.raises(AuthorizationError):
            protected()

def test_roles_required_accepts_valid_role(app, user) -> None:

    user.role = Role.ADMIN

    @roles_required(Role.ADMIN)
    def protected():
        return "OK"

    with app.test_request_context():
        g.current_user = user

        assert protected() == "OK"