from __future__ import annotations
import pytest
from participium.core.exceptions import AuthenticationError
from participium.models.user import User
from participium.services.auth_service import AuthService

# --- COSTANTI DI INPUT ---
VALID_IDENTIFIER = "mario.rossi"
VALID_EMAIL = "mario.rossi@example.com"
VALID_PASSWORD = "password123"
WRONG_PASSWORD = "wrong_password"
NON_EXISTENT_IDENTIFIER = "non.esisto"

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
def auth_service():
    """Inizializza il servizio da testare."""
    return AuthService()

@pytest.fixture
def seed_authenticate_data() -> None:
    """Prepara lo stato del sistema ."""
    pass

@pytest.mark.parametrize("identifier, password, expected_user", [
    (USER_ACTIVE.username, VALID_PASSWORD, USER_ACTIVE),          # TC-01
    (USER_ACTIVE.email, VALID_PASSWORD, USER_ACTIVE),             # TC-02
    (USER_ACTIVE.username.upper(), VALID_PASSWORD, USER_ACTIVE)    # TC-08
])
def test_authenticate_success(auth_service, seed_authenticate_data, identifier, password, expected_user):
    user = auth_service.authenticate(identifier, password)
    
    assert isinstance(user, User)
    assert user.id == expected_user.id
    assert user.username == expected_user.username 
    assert user.is_active is True
    assert user.is_email_verified is True

@pytest.mark.parametrize("identifier, password", [
    (USER_ACTIVE.username, "wrong_pass"),         # TC-03: Password errata
    ("non.esisto", VALID_PASSWORD),               # TC-04: Identificativo inesistente
    (USER_INACTIVE.username, VALID_PASSWORD),     # TC-05: Utente inattivo
    (USER_UNVERIFIED.email, VALID_PASSWORD),      # TC-06: Email non verificata
    ("", VALID_PASSWORD),                         # TC-07: Identificativo vuoto
])
def test_authenticate_failures(auth_service, seed_authenticate_data, identifier, password):
    with pytest.raises(AuthenticationError):
        auth_service.authenticate(identifier, password)