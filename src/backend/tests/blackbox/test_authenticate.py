from __future__ import annotations
import pytest
from participium.core.exceptions import AuthenticationError
from participium.models.user import User
from participium.services.auth_service import AuthService
from unittest.mock import MagicMock
from participium.core.security import hash_password 

VALID_IDENTIFIER = "mario.rossi"
VALID_EMAIL = "mario.rossi@example.com"
VALID_PASSWORD = "password123"

VALID_HASH = hash_password(VALID_PASSWORD)

USER_ACTIVE = User(
    id=101,
    username="mario.rossi",
    first_name="Mario",
    last_name="Rossi",
    email="mario.rossi@example.com",
    password_hash=VALID_HASH,
    is_active=True,
    is_email_verified=True,
    email_notifications_enabled=True
)

USER_INACTIVE = User(
    id=102,
    username="luca.inattivo",
    first_name="Luca",
    last_name="Inattivo",
    email="luca.inattivo@example.com",
    password_hash=VALID_HASH,
    is_active=False,
    is_email_verified=True,
    email_notifications_enabled=True
)

USER_UNVERIFIED = User(
    id=103,
    username="giulia.non.verificata",
    first_name="Giulia",
    last_name="Neri",
    email="giulia.neri@example.com", 
    password_hash=VALID_HASH,
    is_active=True,
    is_email_verified=False, 
    email_notifications_enabled=True
)


@pytest.fixture
def mock_user_repository():
    repo = MagicMock()
    
    def fake_get_by_username(username: str):
        if username.lower() == USER_ACTIVE.username.lower(): return USER_ACTIVE
        if username.lower() == USER_INACTIVE.username.lower(): return USER_INACTIVE
        return None

    def fake_get_by_email(email: str):
        if email.lower() == USER_ACTIVE.email.lower(): return USER_ACTIVE
        if email.lower() == USER_UNVERIFIED.email.lower(): return USER_UNVERIFIED
        return None

    def fake_get_by_username_or_email(value: str):
        return fake_get_by_username(value) or fake_get_by_email(value)

    repo.get_by_username.side_effect = fake_get_by_username
    repo.get_by_email.side_effect = fake_get_by_email
    repo.get_by_username_or_email.side_effect = fake_get_by_username_or_email
    
    return repo


@pytest.fixture
def auth_service(mock_user_repository):
    mock_session = MagicMock()
    mock_token_repository = MagicMock()
    mock_email_gateway = MagicMock()
    
    return AuthService(
        session=mock_session,
        user_repository=mock_user_repository,
        token_repository=mock_token_repository,
        email_gateway=mock_email_gateway
    )




@pytest.mark.parametrize("identifier, password, expected_user", [
    (USER_ACTIVE.username, VALID_PASSWORD, USER_ACTIVE),          
    (USER_ACTIVE.email, VALID_PASSWORD, USER_ACTIVE),             
    (USER_ACTIVE.username.upper(), VALID_PASSWORD, USER_ACTIVE)   
])
def test_authenticate_success(auth_service, identifier, password, expected_user):
    user = auth_service.authenticate(identifier, password)
    
    assert isinstance(user, User)
    assert user.id == expected_user.id
    assert user.username == expected_user.username 
    assert user.is_active is True
    assert user.is_email_verified is True


@pytest.mark.parametrize("identifier, password", [
    (USER_ACTIVE.username, "wrong_pass"),         
    ("non.esisto", VALID_PASSWORD),               
    (USER_INACTIVE.username, VALID_PASSWORD),     
    (USER_UNVERIFIED.email, VALID_PASSWORD),      
    ("", VALID_PASSWORD),                         
])
def test_authenticate_failures(auth_service, identifier, password):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(identifier, password)