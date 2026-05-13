import pytest
from datetime import timedelta

from participium.core.exceptions import ValidationError
from participium.core.utils import utcnow
from participium.models.user import User
from participium.models.token import EmailVerificationToken
from participium.services.auth_service import AuthService


class FakeUserRepo:
    def add(self, user): pass
    def get_by_username(self, username): return None
    def get_by_email(self, email): return None


class FakeTokenRepo:
    def __init__(self, tokens): self.tokens = tokens
    def get_by_token(self, value):
        return next((t for t in self.tokens if t.token == value), None)
    def add(self, token): self.tokens.append(token)


class FakeSession:
    def flush(self): pass
    def commit(self): pass


class FakeEmailGateway:
    def send(self, *args, **kwargs): pass


def make_user():
    return User(
        id=1,
        username="mario",
        first_name="Mario",
        last_name="Rossi",
        email="mario@test.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=False,
    )


def make_token(user, value, delta, used=False):
    return EmailVerificationToken(
        user_id=user.id,
        token=value,
        expires_at=utcnow() + delta,
        is_used=used,
        user=user,
    )


def test_verify_email_success():
    user = make_user()
    token = make_token(user, "OK", timedelta(hours=1))

    service = AuthService(
        FakeSession(),
        FakeUserRepo(),
        FakeTokenRepo([token]),
        FakeEmailGateway(),
    )

    result = service.verify_email("OK")

    assert result.is_email_verified is True
    assert token.is_used is True


def test_verify_email_invalid_token():
    service = AuthService(
        FakeSession(),
        FakeUserRepo(),
        FakeTokenRepo([]),
        FakeEmailGateway(),
    )

    with pytest.raises(ValidationError):
        service.verify_email("NOPE")


def test_verify_email_expired_token():
    user = make_user()
    token = make_token(user, "EXPIRED", timedelta(hours=-1))

    service = AuthService(
        FakeSession(),
        FakeUserRepo(),
        FakeTokenRepo([token]),
        FakeEmailGateway(),
    )

    with pytest.raises(ValidationError):
        service.verify_email("EXPIRED")


def test_verify_email_used_token():
    user = make_user()
    token = make_token(user, "USED", timedelta(hours=1), used=True)

    service = AuthService(
        FakeSession(),
        FakeUserRepo(),
        FakeTokenRepo([token]),
        FakeEmailGateway(),
    )

    with pytest.raises(ValidationError):
        service.verify_email("USED")

