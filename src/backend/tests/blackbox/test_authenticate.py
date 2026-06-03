from __future__ import annotations

import pytest

from participium.core.exceptions import AuthenticationError
from participium.core.security import hash_password
from participium.models.user import User
from participium.services.auth_service import AuthService


VALID_PASSWORD = "password123"


# Fake Infrastructure

class FakeUserRepository:
    def __init__(self, users):
        self.users = users

    def get_by_username_or_email(self, identifier: str):
        return next(
            (
                user
                for user in self.users
                if user.username == identifier or user.email == identifier
            ),
            None,
        )


class FakeTokenRepository:
    pass


class FakeEmailGateway:
    pass


class FakeSession:
    pass


# Fixtures

@pytest.fixture
def active_user():
    return User(
        id=1,
        username="mario.rossi",
        first_name="Mario",
        last_name="Rossi",
        email="mario.rossi@example.com",
        password_hash=hash_password(VALID_PASSWORD),
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )


@pytest.fixture
def inactive_user():
    return User(
        id=2,
        username="luca.inattivo",
        first_name="Luca",
        last_name="Inattivo",
        email="luca.inattivo@example.com",
        password_hash=hash_password(VALID_PASSWORD),
        is_active=False,
        is_email_verified=True,
        email_notifications_enabled=True,
    )


@pytest.fixture
def unverified_user():
    return User(
        id=3,
        username="giulia.non.verificata",
        first_name="Giulia",
        last_name="Neri",
        email="giulia.neri@example.com",
        password_hash=hash_password(VALID_PASSWORD),
        is_active=True,
        is_email_verified=False,
        email_notifications_enabled=True,
    )


@pytest.fixture
def auth_service(active_user, inactive_user, unverified_user):
    users = [active_user, inactive_user, unverified_user]

    return AuthService(
        session=FakeSession(),
        user_repository=FakeUserRepository(users),
        token_repository=FakeTokenRepository(),
        email_gateway=FakeEmailGateway(),
    )


# Tests

# TC1-01
def test_authenticate_with_username_success(auth_service, active_user):
    result = auth_service.authenticate(
        identifier="mario.rossi",
        password=VALID_PASSWORD,
    )

    assert isinstance(result, User)
    assert result.id == active_user.id
    assert result.is_active is True
    assert result.is_email_verified is True


# TC1-02
def test_authenticate_with_email_success(auth_service, active_user):
    result = auth_service.authenticate(
        identifier="mario.rossi@example.com",
        password=VALID_PASSWORD,
    )

    assert isinstance(result, User)
    assert result.id == active_user.id
    assert result.is_active is True
    assert result.is_email_verified is True


# TC1-03
def test_authenticate_wrong_password_raises(auth_service):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            identifier="mario.rossi",
            password="wrong_pass",
        )


# TC1-04
def test_authenticate_unknown_identifier_raises(auth_service):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            identifier="utente.fantasma",
            password=VALID_PASSWORD,
        )


# TC1-05
def test_authenticate_inactive_user_raises(auth_service):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            identifier="luca.inattivo",
            password=VALID_PASSWORD,
        )


# TC1-06
def test_authenticate_unverified_email_raises(auth_service):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            identifier="giulia.neri@example.com",
            password=VALID_PASSWORD,
        )


# TC1-07
def test_authenticate_empty_identifier_raises(auth_service):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            identifier="",
            password=VALID_PASSWORD,
        )


# TC1-08
def test_authenticate_empty_password_raises(auth_service):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            identifier="mario.rossi",
            password="",
        )