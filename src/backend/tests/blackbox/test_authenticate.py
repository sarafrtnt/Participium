from __future__ import annotations

import pytest
from participium.core.exceptions import AuthenticationError
from participium.models.user import User
from participium.services.auth_service import AuthService

VALID_IDENTIFIER = "mario.rossi"
VALID_EMAIL = "mario.rossi@example.com"
VALID_PASSWORD = "password123"
WRONG_PASSWORD = "wrong_password"
NON_EXISTENT_IDENTIFIER = "non.esisto"

# --- UTENTI GLOBALI ---
USER_ACTIVE = User(
    id=101,
    username="mario.rossi",
    first_name="Mario",
    last_name="Rossi",
    email="mario.rossi@example.com",
    password_hash="HASHED_PASSWORD_101",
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
    password_hash="HASHED_PASSWORD_102",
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
    password_hash="HASHED_PASSWORD_103",
    is_active=True,
    is_email_verified=False, 
    email_notifications_enabled=True
)

@pytest.fixture
def seed_authenticate_data() -> None:
    # Popola il sistema con i tre user definiti sopra
    pass

def test_authenticate_success_username(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    authenticated_user = auth_service.authenticate(VALID_IDENTIFIER, VALID_PASSWORD)
    
    assert isinstance(authenticated_user, User)
    assert authenticated_user.id == USER_ACTIVE.id 
    assert authenticated_user.username == USER_ACTIVE.username
    assert authenticated_user.email == USER_ACTIVE.email

def test_authenticate_success_email(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    authenticated_user = auth_service.authenticate(VALID_EMAIL, VALID_PASSWORD)
    
    assert isinstance(authenticated_user, User)
    assert authenticated_user.id == USER_ACTIVE.id 
    assert authenticated_user.email == USER_ACTIVE.email

def test_authenticate_invalid_credentials(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(VALID_IDENTIFIER, WRONG_PASSWORD)

def test_authenticate_user_not_found(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(NON_EXISTENT_IDENTIFIER, VALID_PASSWORD)

def test_authenticate_inactive_user(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(USER_INACTIVE.username, VALID_PASSWORD) 

def test_authenticate_unverified_email(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(USER_UNVERIFIED.email, VALID_PASSWORD) 
        
def test_authenticate_empty_identifier(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    with pytest.raises(AuthenticationError):
        auth_service.authenticate("", VALID_PASSWORD)

def test_authenticate_username_case_insensitive(seed_authenticate_data: None) -> None:
    auth_service = AuthService()
    authenticated_user = auth_service.authenticate(USER_ACTIVE.username.upper(), VALID_PASSWORD)
    
    assert isinstance(authenticated_user, User)
    assert authenticated_user.id == USER_ACTIVE.id