from __future__ import annotations

from datetime import datetime, timedelta
from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import ValidationError
from participium.models.enums import Role
from participium.models.token import EmailVerificationToken
from participium.models.user import User
from participium.services.auth_service import AuthService


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def user_repository():
    repo = MagicMock()
    repo.get_by_username.return_value = None
    repo.get_by_email.return_value = None
    return repo


@pytest.fixture
def token_repository():
    return MagicMock()


@pytest.fixture
def email_gateway():
    return MagicMock()


@pytest.fixture
def service(session, user_repository, token_repository, email_gateway):
    return AuthService(
        session=session,
        user_repository=user_repository,
        token_repository=token_repository,
        email_gateway=email_gateway,
    )


@pytest.fixture
def valid_payload():
    return {
        "username": " nuovo.user ",
        "first_name": " Mario ",
        "last_name": " Rossi ",
        "email": " MARIO@example.com ",
        "password": "password123",
    }


def make_user(
    *,
    user_id: int = 1,
    username: str = "mario",
    first_name: str = "Mario",
    last_name: str = "Rossi",
    email: str = "mario@example.com",
    is_email_verified: bool = False,
):
    return User(
        id=user_id,
        username=username,
        first_name=first_name,
        last_name=last_name,
        email=email,
        password_hash="HASH",
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=is_email_verified,
    )


def make_token(
    *,
    user: User,
    token_value: str,
    expires_at: datetime,
    is_used: bool,
):
    token = EmailVerificationToken(
        user_id=user.id,
        token=token_value,
        expires_at=expires_at,
        is_used=is_used,
    )
    token.user = user
    return token


class TestRegisterUser:
    def test_missing_required_field_raises_validation_error(
        self,
        service,
        user_repository,
        token_repository,
        session,
        valid_payload,
    ):
        payload = dict(valid_payload)
        payload.pop("password")

        with pytest.raises(ValidationError, match="Missing required fields: password"):
            service.register_user(payload)

        user_repository.add.assert_not_called()
        token_repository.add.assert_not_called()
        session.commit.assert_not_called()

    def test_existing_username_raises_validation_error(
        self,
        service,
        user_repository,
        token_repository,
        session,
        valid_payload,
    ):
        user_repository.get_by_username.return_value = MagicMock()
        payload = dict(valid_payload)
        payload["username"] = "existing"

        with pytest.raises(ValidationError, match="Username already in use."):
            service.register_user(payload)

        user_repository.add.assert_not_called()
        token_repository.add.assert_not_called()
        session.commit.assert_not_called()

    def test_existing_email_raises_validation_error(
        self,
        service,
        user_repository,
        token_repository,
        session,
        valid_payload,
    ):
        user_repository.get_by_username.return_value = None
        user_repository.get_by_email.return_value = MagicMock()
        payload = dict(valid_payload)
        payload["email"] = "existing@example.com"

        with pytest.raises(ValidationError, match="Email already in use."):
            service.register_user(payload)

        user_repository.add.assert_not_called()
        token_repository.add.assert_not_called()
        session.commit.assert_not_called()

    def test_success_without_verification_base_url(
        self,
        service,
        user_repository,
        token_repository,
        email_gateway,
        session,
        valid_payload,
    ):
        user, verification_url = service.register_user(valid_payload)

        assert isinstance(user, User)
        assert user.username == "nuovo.user"
        assert user.first_name == "Mario"
        assert user.last_name == "Rossi"
        assert user.email == "mario@example.com"
        assert user.password_hash != "password123"
        assert user.role == Role.CITIZEN
        assert user.is_active is True
        assert user.is_email_verified is False
        assert user.email_notifications_enabled is True
        assert verification_url is None

        user_repository.add.assert_called_once_with(user)
        token_repository.add.assert_called_once()

        added_token = token_repository.add.call_args.args[0]

        assert isinstance(added_token, EmailVerificationToken)
        assert added_token.user_id == user.id
        assert added_token.is_used is False

        session.flush.assert_called_once_with()
        session.commit.assert_called_once_with()
        email_gateway.send.assert_not_called()

    def test_success_with_verification_base_url_sends_email(
        self,
        service,
        user_repository,
        token_repository,
        email_gateway,
        session,
        valid_payload,
    ):
        user, verification_url = service.register_user(
            valid_payload,
            verification_base_url="https://example.com/verify/",
        )

        added_token = token_repository.add.call_args.args[0]

        assert verification_url == f"https://example.com/verify/{added_token.token}"

        email_gateway.send.assert_called_once_with(
            recipient=user.email,
            subject="Verify your Participium account",
            body=f"Open this link to verify your account: {verification_url}",
        )
        user_repository.add.assert_called_once_with(user)
        token_repository.add.assert_called_once()
        session.flush.assert_called_once_with()
        session.commit.assert_called_once_with()


class TestVerifyEmail:
    def test_invalid_token_raises_validation_error(
        self,
        service,
        token_repository,
        session,
    ):
        token_repository.get_by_token.return_value = None

        with pytest.raises(ValidationError, match="Verification token is invalid."):
            service.verify_email("missing-token")

        session.commit.assert_not_called()

    def test_used_token_raises_validation_error(
        self,
        service,
        token_repository,
        session,
    ):
        user = make_user(is_email_verified=False)
        token = make_token(
            user=user,
            token_value="used-token",
            expires_at=datetime.utcnow() + timedelta(hours=1),
            is_used=True,
        )
        token_repository.get_by_token.return_value = token

        with pytest.raises(ValidationError, match="Verification token is invalid."):
            service.verify_email("used-token")

        assert user.is_email_verified is False
        session.commit.assert_not_called()

    def test_expired_token_raises_validation_error(
        self,
        service,
        token_repository,
        session,
    ):
        user = make_user(is_email_verified=False)
        token = make_token(
            user=user,
            token_value="expired-token",
            expires_at=datetime.utcnow() - timedelta(hours=1),
            is_used=False,
        )
        token_repository.get_by_token.return_value = token

        with pytest.raises(ValidationError, match="Verification token has expired."):
            service.verify_email("expired-token")

        assert token.is_used is False
        assert user.is_email_verified is False
        session.commit.assert_not_called()

    def test_valid_token_marks_token_used_and_user_verified(
        self,
        service,
        token_repository,
        session,
    ):
        user = make_user(is_email_verified=False)
        token = make_token(
            user=user,
            token_value="valid-token",
            expires_at=datetime.utcnow() + timedelta(hours=1),
            is_used=False,
        )
        token_repository.get_by_token.return_value = token

        result = service.verify_email("valid-token")

        assert result == user
        assert token.is_used is True
        assert user.is_email_verified is True
        session.commit.assert_called_once_with()