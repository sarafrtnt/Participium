from __future__ import annotations

from datetime import timedelta
from unittest.mock import Mock

import pytest

from participium.core.exceptions import AuthenticationError, ValidationError
from participium.core.security import hash_password
from participium.core.utils import utcnow
from participium.models.enums import Role
from participium.models.token import EmailVerificationToken
from participium.models.user import User
from participium.repositories.token_repository import TokenRepository
from participium.repositories.user_repository import UserRepository
from participium.services.auth_service import AuthService


@pytest.mark.integration
def test_register_user_persists_user_and_token(db_session):
    user_repository = UserRepository(db_session)
    token_repository = TokenRepository(db_session)

    email_gateway = Mock()

    service = AuthService(
        db_session,
        user_repository,
        token_repository,
        email_gateway,
    )

    payload = {
        "username": "mrossi",
        "first_name": "Mario",
        "last_name": "Rossi",
        "email": "mario@example.com",
        "password": "Password123!",
    }

    user, verification_url = service.register_user(
        payload,
        verification_base_url="http://localhost/verify",
    )

    db_session.expire_all()

    persisted_user = user_repository.get_by_email("mario@example.com")

    assert persisted_user is not None
    assert persisted_user.username == "mrossi"
    assert persisted_user.role == Role.CITIZEN
    assert persisted_user.is_email_verified is False

    assert persisted_user.password_hash != "Password123!"

    tokens = token_repository.list_for_user(persisted_user.id)

    assert len(tokens) == 1
    assert tokens[0].is_used is False

    assert verification_url is not None
    assert tokens[0].token in verification_url

    email_gateway.send.assert_called_once()


@pytest.mark.integration
def test_verify_email_marks_token_used_and_user_verified(db_session):
    user_repository = UserRepository(db_session)
    token_repository = TokenRepository(db_session)

    email_gateway = Mock()

    service = AuthService(
        db_session,
        user_repository,
        token_repository,
        email_gateway,
    )

    user = User(
        username="verifieduser",
        first_name="Mario",
        last_name="Rossi",
        email="verified@example.com",
        password_hash=hash_password("Password123!"),
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=False,
        email_notifications_enabled=True,
    )

    db_session.add(user)
    db_session.flush()

    token = EmailVerificationToken(
        user_id=user.id,
        token="valid-token",
        expires_at=utcnow() + timedelta(hours=24),
        is_used=False,
    )

    db_session.add(token)
    db_session.commit()

    verified_user = service.verify_email("valid-token")

    db_session.expire_all()

    updated_user = user_repository.get_by_id(user.id)
    updated_token = token_repository.get_by_token("valid-token")

    assert verified_user.id == user.id

    assert updated_user.is_email_verified is True
    assert updated_token.is_used is True


@pytest.mark.integration
def test_authenticate_returns_user_for_valid_credentials(db_session):
    user_repository = UserRepository(db_session)
    token_repository = TokenRepository(db_session)

    email_gateway = Mock()

    service = AuthService(
        db_session,
        user_repository,
        token_repository,
        email_gateway,
    )

    user = User(
        username="authuser",
        first_name="Mario",
        last_name="Rossi",
        email="auth@example.com",
        password_hash=hash_password("Password123!"),
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )

    db_session.add(user)
    db_session.commit()

    authenticated = service.authenticate(
        "authuser",
        "Password123!",
    )

    assert authenticated.id == user.id


@pytest.mark.integration
def test_authenticate_raises_error_for_wrong_password(db_session):
    user_repository = UserRepository(db_session)
    token_repository = TokenRepository(db_session)

    email_gateway = Mock()

    service = AuthService(
        db_session,
        user_repository,
        token_repository,
        email_gateway,
    )

    user = User(
        username="wrongpass",
        first_name="Mario",
        last_name="Rossi",
        email="wrong@example.com",
        password_hash=hash_password("CorrectPassword123!"),
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )

    db_session.add(user)
    db_session.commit()

    with pytest.raises(AuthenticationError):
        service.authenticate(
            "wrongpass",
            "WrongPassword",
        )


@pytest.mark.integration
def test_authenticate_raises_error_if_email_not_verified(db_session):
    user_repository = UserRepository(db_session)
    token_repository = TokenRepository(db_session)

    email_gateway = Mock()

    service = AuthService(
        db_session,
        user_repository,
        token_repository,
        email_gateway,
    )

    user = User(
        username="notverified",
        first_name="Mario",
        last_name="Rossi",
        email="notverified@example.com",
        password_hash=hash_password("Password123!"),
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=False,
        email_notifications_enabled=True,
    )

    db_session.add(user)
    db_session.commit()

    with pytest.raises(AuthenticationError):
        service.authenticate(
            "notverified",
            "Password123!",
        )