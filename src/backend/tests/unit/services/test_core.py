from participium.core.exceptions import DomainError
from participium.core.auth import current_user, login_required, login_user, logout_user, roles_required 
from participium.models.enums import Role
from participium.core.utils import utcnow, parse_date, build_csv
from participium.core.security import generate_token
from participium.models.user import User
from participium.core.exceptions import AuthenticationError, AuthorizationError 
from flask import Flask, g, session
from datetime import datetime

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

def test_generate_token_returns_string() -> None:
    token = generate_token()

    assert isinstance(token, str)
    assert len(token) > 0

def test_domain_error_overrides_status_code() -> None:
    error = DomainError(
        "Custom error",
        status_code=403,
    )

    assert error.status_code == 403
    assert str(error) == "Custom error"



def test_utcnow_returns_datetime() -> None:
    result = utcnow()

    assert isinstance(result, datetime)

def test_parse_date_returns_none_for_empty_values() -> None:
    assert parse_date(None) is None
    assert parse_date("") is None

def test_parse_date_parses_isoformat() -> None:
    result = parse_date("2024-01-01T12:00:00")

    assert result.year == 2024

def test_parse_date_raises_value_error_for_invalid_dates() -> None:
    with pytest.raises(ValueError):
        parse_date("not-a-date")

def test_build_csv_returns_csv_string() -> None:
    rows = [
        {"name": "Eleonora", "age": 24},
        {"name": "Luca", "age": 25},
    ]

    result = build_csv(
        rows,
        fieldnames=["name", "age"],
    )

    assert "name,age" in result
    assert "Eleonora,24" in result
    assert "Luca,25" in result

