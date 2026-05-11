import pytest
from datetime import datetime, timedelta
from unittest.mock import Mock, patch

from participium.services.auth_service import AuthService
from participium.core.exceptions import ValidationError, AuthenticationError
from participium.models.enums import Role


# ==============================================================================
# TEST PER: register_user
# ==============================================================================

def test_register_user_blocca_se_manca_la_password():
    fake_session = Mock()
    fake_user_repo = Mock()
    fake_token_repo = Mock()
    fake_email_gateway = Mock()

    service = AuthService(fake_session, fake_user_repo, fake_token_repo, fake_email_gateway)

    payload_incompleto = {
        "username": "studente99",
        "first_name": "Mario",
        "last_name": "Rossi",
        "email": "mario@universita.it"
    }

    with pytest.raises(ValidationError, match="Missing required fields: password"):
        service.register_user(payload_incompleto)
        
    fake_user_repo.add.assert_not_called()


def test_register_user_blocca_se_username_esiste_gia():
    fake_user_repo = Mock()
    fake_user_repo.get_by_username.return_value = Mock() 
    
    service = AuthService(Mock(), fake_user_repo, Mock(), Mock())

    payload = {
        "username": "studente99", "first_name": "M", "last_name": "R", 
        "email": "m@m.it", "password": "123"
    }

    with pytest.raises(ValidationError, match="Username already in use."):
        service.register_user(payload)


@patch("participium.services.auth_service.hash_password")
@patch("participium.services.auth_service.generate_token")
def test_register_user_successo_e_invia_email(mock_generate_token, mock_hash_password):
    mock_hash_password.return_value = "password_criptata"
    mock_generate_token.return_value = "token-segreto-123"

    fake_session = Mock()
    fake_user_repo = Mock()
    fake_token_repo = Mock()
    fake_email_gateway = Mock()

    fake_user_repo.get_by_username.return_value = None
    fake_user_repo.get_by_email.return_value = None

    service = AuthService(fake_session, fake_user_repo, fake_token_repo, fake_email_gateway)

    payload = {
        "username": "mario", "first_name": "Mario", "last_name": "Rossi", 
        "email": "mario@test.it", "password": "123"
    }


    user, link = service.register_user(payload, verification_base_url="http://sito.it/verifica")

    assert user.username == "mario"
    assert user.password_hash == "password_criptata"
    assert link == "http://sito.it/verifica/token-segreto-123"
    

    fake_email_gateway.send.assert_called_once()
    fake_user_repo.add.assert_called_once()
    fake_session.commit.assert_called_once()

@patch("participium.services.auth_service.hash_password")
@patch("participium.services.auth_service.generate_token")
def test_register_user_successo_senza_inviare_email(mock_generate_token, mock_hash_password):
    mock_hash_password.return_value = "password_criptata"
    mock_generate_token.return_value = "token-segreto-123"

    fake_session = Mock()
    fake_user_repo = Mock()
    fake_token_repo = Mock()
    fake_email_gateway = Mock()

    fake_user_repo.get_by_username.return_value = None
    fake_user_repo.get_by_email.return_value = None

    service = AuthService(fake_session, fake_user_repo, fake_token_repo, fake_email_gateway)

    payload = {
        "username": "mario_silenzioso", 
        "first_name": "Mario", 
        "last_name": "Rossi", 
        "email": "mario.silenzioso@test.it", 
        "password": "123"
    }

    user, link = service.register_user(payload)

    assert user.username == "mario_silenzioso"
    assert link is None
    
    fake_email_gateway.send.assert_not_called()
    
    fake_user_repo.add.assert_called_once()
    fake_token_repo.add.assert_called_once()
    fake_session.commit.assert_called_once()


# ==============================================================================
# TEST PER: verify_email
# ==============================================================================

def test_verify_email_blocca_se_token_non_esiste():

    fake_token_repo = Mock()
    fake_token_repo.get_by_token.return_value = None

    service = AuthService(Mock(), Mock(), fake_token_repo, Mock())

    with pytest.raises(ValidationError, match="Verification token is invalid."):
        service.verify_email("token-inventato")


@patch("participium.services.auth_service.utcnow")
def test_verify_email_blocca_se_token_scaduto(mock_utcnow):
    mock_utcnow.return_value = datetime(2024, 1, 2)

    fake_token = Mock()
    fake_token.is_used = False
    fake_token.expires_at = datetime(2024, 1, 1)

    fake_token_repo = Mock()
    fake_token_repo.get_by_token.return_value = fake_token

    service = AuthService(Mock(), Mock(), fake_token_repo, Mock())

    with pytest.raises(ValidationError, match="Verification token has expired."):
        service.verify_email("token-scaduto")


@patch("participium.services.auth_service.utcnow")
def test_verify_email_successo(mock_utcnow):
    mock_utcnow.return_value = datetime(2024, 1, 1)


    fake_token = Mock()
    fake_token.is_used = False
    fake_token.expires_at = datetime(2024, 1, 10)
    fake_token.user.is_email_verified = False

    fake_token_repo = Mock()
    fake_token_repo.get_by_token.return_value = fake_token
    fake_session = Mock()

    service = AuthService(fake_session, Mock(), fake_token_repo, Mock())


    utente_verificato = service.verify_email("token-giusto")

    assert fake_token.is_used is True
    assert utente_verificato.is_email_verified is True 
    fake_session.commit.assert_called_once()

def test_register_user_blocca_se_email_esiste_gia():
    fake_user_repo = Mock()
    
    fake_user_repo.get_by_username.return_value = None 
    fake_user_repo.get_by_email.return_value = Mock() 
    
    service = AuthService(Mock(), fake_user_repo, Mock(), Mock())

    payload = {
        "username": "nuovo_studente", 
        "first_name": "Luigi", 
        "last_name": "Verdi", 
        "email": "luigi@universita.it", 
        "password": "password_sicura"
    }

    with pytest.raises(ValidationError, match="Email already in use."):
        service.register_user(payload)
        
    fake_user_repo.add.assert_not_called()

# ==============================================================================
# TEST PER: authenticate
# ==============================================================================

def test_authenticate_blocca_se_utente_non_trovato():
    fake_user_repo = Mock()
    fake_user_repo.get_by_username_or_email.return_value = None # Utente non esiste

    service = AuthService(Mock(), fake_user_repo, Mock(), Mock())

    with pytest.raises(AuthenticationError, match="Invalid credentials."):
        service.authenticate("fantasma", "password")


@patch("participium.services.auth_service.verify_password")
def test_authenticate_blocca_se_password_errata(mock_verify_password):
    fake_user = Mock()
    fake_user.is_active = True

    fake_user_repo = Mock()
    fake_user_repo.get_by_username_or_email.return_value = fake_user

    mock_verify_password.return_value = False 

    service = AuthService(Mock(), fake_user_repo, Mock(), Mock())

    with pytest.raises(AuthenticationError, match="Invalid credentials."):
        service.authenticate("mario", "password_sbagliata")


@patch("participium.services.auth_service.verify_password")
def test_authenticate_blocca_se_email_non_verificata(mock_verify_password):
    fake_user = Mock()
    fake_user.is_active = True
    fake_user.is_email_verified = False

    fake_user_repo = Mock()
    fake_user_repo.get_by_username_or_email.return_value = fake_user

    mock_verify_password.return_value = True # La password è giusta

    service = AuthService(Mock(), fake_user_repo, Mock(), Mock())

    with pytest.raises(AuthenticationError, match="Email verification is required before login."):
        service.authenticate("mario", "password_giusta")


@patch("participium.services.auth_service.verify_password")
def test_authenticate_successo(mock_verify_password):

    fake_user = Mock()
    fake_user.is_active = True
    fake_user.is_email_verified = True

    fake_user_repo = Mock()
    fake_user_repo.get_by_username_or_email.return_value = fake_user

    mock_verify_password.return_value = True # Password corretta

    service = AuthService(Mock(), fake_user_repo, Mock(), Mock())


    utente_loggato = service.authenticate("mario", "password_giusta")


    assert utente_loggato == fake_user