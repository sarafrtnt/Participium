from __future__ import annotations

import pytest

from participium.core.exceptions import AuthenticationError
from participium.models.enums import Role
from participium.models.user import User
from participium.services.auth_service import AuthService
from participium.core.security import hash_password



# Fake Infrastructure

class FakeUserRepository:

    def __init__(self, users):
        self.users = users

    def get_by_username_or_email(self, identifier: str):

        identifier = identifier.strip()

        for user in self.users:

            if user.username == identifier or user.email == identifier:
                return user

        return None


class FakeTokenRepository:
    def add(self, token):
        pass


class FakeSession:
    def flush(self):
        pass

    def commit(self):
        pass


class FakeEmailGateway:
    def send(self, *args, **kwargs):
        pass



# Test Users

VALID_PASSWORD = "password123"
VALID_HASH = hash_password(VALID_PASSWORD)

USER_ACTIVE = User(
    id=101,
    username="mario.rossi",
    first_name="Mario",
    last_name="Rossi",
    email="mario.rossi@example.com",
    password_hash=VALID_HASH,
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=True,
    email_notifications_enabled=True,
)

USER_INACTIVE = User(
    id=102,
    username="luca.inattivo",
    first_name="Luca",
    last_name="Inattivo",
    email="luca.inattivo@example.com",
    password_hash=VALID_HASH,
    role=Role.CITIZEN,
    is_active=False,
    is_email_verified=True,
    email_notifications_enabled=True,
)

USER_UNVERIFIED = User(
    id=103,
    username="giulia.neri",
    first_name="Giulia",
    last_name="Neri",
    email="giulia.neri@example.com",
    password_hash=VALID_HASH,
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=False,
    email_notifications_enabled=True,
)


# Fixture 


@pytest.fixture
def auth_service():

    users = [USER_ACTIVE, USER_INACTIVE, USER_UNVERIFIED]

    return AuthService(
        session=FakeSession(),
        user_repository=FakeUserRepository(users),
        token_repository=FakeTokenRepository(),
        email_gateway=FakeEmailGateway(),
    )



# Success cases


@pytest.mark.parametrize(
    "identifier",
    [
        USER_ACTIVE.username,
        USER_ACTIVE.email,
    ],
)
def test_authenticate_success(auth_service, identifier):

    user = auth_service.authenticate(identifier, VALID_PASSWORD)

    assert isinstance(user, User)
    assert user.id == USER_ACTIVE.id
    assert user.is_active is True
    assert user.is_email_verified is True



# Failure Cases


@pytest.mark.parametrize(
    "identifier, password",
    [

        # password errata
        (USER_ACTIVE.username, "wrong_pass"),

        # utente inesistente
        ("non.esiste", VALID_PASSWORD),

        # utente inattivo
        (USER_INACTIVE.username, VALID_PASSWORD),

        # email non verificata
        (USER_UNVERIFIED.email, VALID_PASSWORD),

        # identificatore vuoto
        ("", VALID_PASSWORD),
    ],
)
def test_authenticate_failures(auth_service, identifier, password):

    with pytest.raises(AuthenticationError):

        auth_service.authenticate(identifier, password)