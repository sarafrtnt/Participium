import pytest
from datetime import datetime, timedelta

from participium.models.token import EmailVerificationToken
from participium.repositories.token_repository import TokenRepository

pytestmark = pytest.mark.integration

class TestTokenRepositoryIntegration:

    def test_add_and_get_by_token(self, session):
        repo = TokenRepository(session)
        expiration = datetime.now() + timedelta(days=1)
        
        token_obj = EmailVerificationToken(
            user_id=1,
            token="secret-token-123",
            expires_at=expiration,
            is_used=False
        )
        
        result = repo.add(token_obj)
        session.commit()
        
        assert result.id is not None
        
        fetched = repo.get_by_token("secret-token-123")
        assert fetched is not None
        assert fetched.user_id == 1
        assert fetched.is_used is False
        
        assert repo.get_by_token("invalid-token") is None

    def test_list_for_user(self, session):
        repo = TokenRepository(session)
        expiration = datetime.now() + timedelta(days=1)
        
        t1 = EmailVerificationToken(user_id=10, token="tok-1", expires_at=expiration)
        t2 = EmailVerificationToken(user_id=10, token="tok-2", expires_at=expiration, is_used=True)
        t3 = EmailVerificationToken(user_id=20, token="tok-3", expires_at=expiration)
        
        session.add_all([t1, t2, t3])
        session.commit()
        
        user_10_tokens = repo.list_for_user(10)
        user_20_tokens = repo.list_for_user(20)
        user_99_tokens = repo.list_for_user(99) 
        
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

        assert "tok-3" not in tokens_10_strings