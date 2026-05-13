import pytest
from datetime import timedelta

from participium.core.exceptions import ValidationError
from participium.core.utils import utcnow
from participium.models.user import User
from participium.models.token import EmailVerificationToken
from participium.services.auth_service import AuthService
from unittest.mock import Mock

from datetime import timedelta
from participium.core.utils import utcnow
from participium.models.token import EmailVerificationToken



class FakeUserRepo:
    def add(self, user): pass
    def get_by_username(self, username): return None
    def get_by_email(self, email): return None

@pytest.fixture
def auth_service_bundle() -> dict[str, object]:
    session = Mock()
    user_repository = Mock()
    token_repository = Mock()
    email_gateway = Mock()

    service = AuthService(
        session=session,
        user_repository=user_repository,
        token_repository=token_repository,
        email_gateway=email_gateway,
    )

    return {
        "service": service,
        "session": session,
        "token_repository": token_repository,
    }

class FakeTokenRepo:
    def __init__(self, tokens): self.tokens = tokens
    def get_by_token(self, value):
        return next((t for t in self.tokens if t.token == value), None)
    def add(self, token): self.tokens.append(token)

    token_repository = auth_service_bundle["token_repository"]

    valid_token = EmailVerificationToken(
        id=1,
        user_id=PENDING_VERIFICATION_USER.id,
        token=VALID_TOKEN,
        expires_at=utcnow() + timedelta(hours=24),
        is_used=False,
    )
    valid_token.user = PENDING_VERIFICATION_USER

    used_token = EmailVerificationToken(
        id=2,
        user_id=USED_TOKEN_USER.id,
        token=USED_TOKEN,
        expires_at=utcnow() + timedelta(hours=24),
        is_used=True,
    )
    used_token.user = USED_TOKEN_USER

    expired_token = EmailVerificationToken(
        id=3,
        user_id=EXPIRED_TOKEN_USER.id,
        token=EXPIRED_TOKEN,
        expires_at=utcnow() - timedelta(hours=24),
        is_used=False,
    )
    expired_token.user = EXPIRED_TOKEN_USER

    tokens = {
        VALID_TOKEN: valid_token,
        USED_TOKEN: used_token,
        EXPIRED_TOKEN: expired_token,
    }

    token_repository.get_by_token.side_effect = (
        lambda token_value: tokens.get(token_value)
    )

    return auth_service_bundle

class FakeSession:
    def flush(self): pass
    def commit(self): pass

    session.commit.assert_called_once_with()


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