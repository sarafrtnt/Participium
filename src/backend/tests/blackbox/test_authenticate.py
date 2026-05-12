from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import MagicMock

from participium.core.exceptions import AuthenticationError
from participium.core.security import hash_password
from participium.models.base import Base
from participium.models.user import User
from participium.repositories.user_repository import UserRepository
from participium.repositories.token_repository import TokenRepository
from participium.services.auth_service import AuthService


VALID_PASSWORD = "password123"


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:", future=True)

    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture
def seeded_users(session):
    pwd_hash = hash_password(VALID_PASSWORD)

    users = {
        "active": User(
            username="mario.rossi",
            first_name="Mario",
            last_name="Rossi",
            email="mario.rossi@example.com",
            password_hash=pwd_hash,
            is_active=True,
            is_email_verified=True,
            email_notifications_enabled=True,
        ),

        "inactive": User(
            username="luca.inattivo",
            first_name="Luca",
            last_name="Inattivo",
            email="luca.inattivo@example.com",
            password_hash=pwd_hash,
            is_active=False,
            is_email_verified=True,
            email_notifications_enabled=True,
        ),

        "unverified": User(
            username="giulia.non.verificata",
            first_name="Giulia",
            last_name="Neri",
            email="giulia.neri@example.com",
            password_hash=pwd_hash,
            is_active=True,
            is_email_verified=False,
            email_notifications_enabled=True,
        ),
    }

    session.add_all(users.values())
    session.commit()

    return users


@pytest.fixture
def auth_service(session, seeded_users):
    return AuthService(
        session=session,
        user_repository=UserRepository(session),
        token_repository=TokenRepository(session),
        email_gateway=MagicMock(),
    )


@pytest.mark.parametrize(
    "identifier",
    [
        "mario.rossi",
        "mario.rossi@example.com",
        "   mario.rossi   ",   # verifica strip()
    ],
)
def test_authenticate_active_user_returns_user(
    auth_service,
    seeded_users,
    identifier,
):
    """Utente attivo e verificato con credenziali corrette."""

    user = auth_service.authenticate(identifier, VALID_PASSWORD)

    assert isinstance(user, User)
    assert user.id == seeded_users["active"].id
    assert user.is_active is True
    assert user.is_email_verified is True


def test_authenticate_wrong_password_raises(
    auth_service,
    seeded_users,
):
    """Password errata."""

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            "mario.rossi",
            "wrong_pass",
        )


def test_authenticate_unknown_identifier_raises(auth_service):
    """Identifier inesistente."""

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            "utente.fantasma",
            VALID_PASSWORD,
        )


def test_authenticate_empty_identifier_raises(auth_service):
    """Identifier vuoto."""

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            "",
            VALID_PASSWORD,
        )


def test_authenticate_empty_password_raises(
    auth_service,
    seeded_users,
):
    """Password vuota."""

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            "mario.rossi",
            "",
        )


def test_authenticate_inactive_user_raises(
    auth_service,
    seeded_users,
):
    """Utente inattivo."""

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            seeded_users["inactive"].username,
            VALID_PASSWORD,
        )


def test_authenticate_unverified_email_raises(
    auth_service,
    seeded_users,
):
    """Email non verificata."""

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(
            seeded_users["unverified"].email,
            VALID_PASSWORD,
        )