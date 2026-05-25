import pytest
from datetime import datetime, timedelta

from participium.models.token import EmailVerificationToken
from participium.repositories.token_repository import TokenRepository

pytestmark = pytest.mark.integration

class TestTokenRepositoryIntegration:

    def test_add_and_get_by_token(self, session):
        """Verifica l'inserimento di un token e il suo recupero tramite la stringa token."""
        repo = TokenRepository(session)
        expiration = datetime.now() + timedelta(days=1)
        
        # Setup: Creiamo l'entità token rispettando i campi obbligatori
        token_obj = EmailVerificationToken(
            user_id=1,
            token="secret-token-123",
            expires_at=expiration,
            is_used=False
        )
        
        # Act: Aggiungiamo al DB
        result = repo.add(token_obj)
        session.commit()
        
        # Assert: Controllo salvataggio
        assert result.id is not None
        
        # Act & Assert: Recupero tramite token corretto
        fetched = repo.get_by_token("secret-token-123")
        assert fetched is not None
        assert fetched.user_id == 1
        assert fetched.is_used is False
        
        # Act & Assert: Recupero fallito con token inesistente
        assert repo.get_by_token("invalid-token") is None

    def test_list_for_user(self, session):
        """Verifica che la ricerca per user_id estragga solo i token dell'utente specificato."""
        repo = TokenRepository(session)
        expiration = datetime.now() + timedelta(days=1)
        
        # Setup: Creiamo due token per l'utente 10 e uno per l'utente 20
        t1 = EmailVerificationToken(user_id=10, token="tok-1", expires_at=expiration)
        t2 = EmailVerificationToken(user_id=10, token="tok-2", expires_at=expiration, is_used=True)
        t3 = EmailVerificationToken(user_id=20, token="tok-3", expires_at=expiration)
        
        session.add_all([t1, t2, t3])
        session.commit()
        
        # Act: Cerchiamo per i vari utenti
        user_10_tokens = repo.list_for_user(10)
        user_20_tokens = repo.list_for_user(20)
        user_99_tokens = repo.list_for_user(99) # Utente senza token
        
        # Assert
        assert len(user_10_tokens) == 2
        tokens_10_strings = [t.token for t in user_10_tokens]
        assert "tok-1" in tokens_10_strings
        assert "tok-2" in tokens_10_strings
        
        assert len(user_20_tokens) == 1
        assert user_20_tokens[0].token == "tok-3"
        
        assert len(user_99_tokens) == 0

        tokens_20_strings = [t.token for t in user_20_tokens]
        
        assert "tok-1" not in tokens_20_strings
        assert "tok-2" not in tokens_20_strings

        # e i token dell'utente 20 NON devono comparire nella lista dell'utente 10
        assert "tok-3" not in tokens_10_strings