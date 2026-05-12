from __future__ import annotations

import pytest

from participium.core.exceptions import ValidationError
from participium.models.user import User
from participium.services.auth_service import AuthService
from unittest.mock import Mock

from datetime import timedelta
from participium.core.utils import utcnow
from participium.models.token import EmailVerificationToken



VALID_TOKEN = "VALID_TOKEN_FOR_MARIA_ROSSI"
INVALID_TOKEN = "INVALID_TOKEN"
EXPIRED_TOKEN = "EXPIRED_TOKEN_FOR_GIULIA_NERI"
USED_TOKEN = "USED_TOKEN_FOR_LUCA_BIANCHI"

PENDING_VERIFICATION_USER = User(
    id=101,
    username="maria.rossi",
    first_name="Maria",
    last_name="Rossi",
    email="maria.rossi@example.com",
    password_hash="HASHED_PASSWORD_101",
    is_active=True,
    is_email_verified=False,
)

USED_TOKEN_USER = User(
    id=102,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash="HASHED_PASSWORD_102",
    is_active=True,
    is_email_verified=True,
)

EXPIRED_TOKEN_USER = User(
    id=103,
    username="giulia.neri",
    first_name="Giulia",
    last_name="Neri",
    email="giulia.neri@example.com",
    password_hash="HASHED_PASSWORD_103",
    is_active=True,
    is_email_verified=False,
)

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

@pytest.fixture
def seed_verify_email_data(
    auth_service_bundle: dict[str, object],
) -> dict[str, object]:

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

#@pytest.mark.skip(reason="Disabled.")
def test_verify_email_success(
    seed_verify_email_data: dict[str, object],
) -> None:
    auth_service = seed_verify_email_data["service"]
    session = seed_verify_email_data["session"]
    token_value = VALID_TOKEN

    verified_user = auth_service.verify_email(token_value)

    assert isinstance(verified_user, User)
    assert verified_user.id == PENDING_VERIFICATION_USER.id
    assert verified_user.username == PENDING_VERIFICATION_USER.username
    assert verified_user.first_name == PENDING_VERIFICATION_USER.first_name
    assert verified_user.last_name == PENDING_VERIFICATION_USER.last_name
    assert verified_user.email == PENDING_VERIFICATION_USER.email
    assert verified_user.is_email_verified is True

    session.commit.assert_called_once_with()


#@pytest.mark.skip(reason="Disabled.")
def test_verify_email_invalid_token(
    seed_verify_email_data: dict[str, object],
) -> None:

    auth_service = seed_verify_email_data["service"]
    token_value = INVALID_TOKEN

    with pytest.raises(ValidationError):
        auth_service.verify_email(token_value)


#@pytest.mark.skip(reason="Disabled.")
def test_verify_email_expired_token(
    seed_verify_email_data: dict[str, object],
) -> None:

    auth_service = seed_verify_email_data["service"]
    token_value = EXPIRED_TOKEN

    with pytest.raises(ValidationError):
        auth_service.verify_email(token_value)


def test_verify_email_used_token(
    seed_verify_email_data: dict[str, object],
) -> None:

    auth_service = seed_verify_email_data["service"]

    with pytest.raises(ValidationError):
        auth_service.verify_email(USED_TOKEN)