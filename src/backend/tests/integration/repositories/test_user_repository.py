import pytest
from datetime import datetime, timedelta

from participium.models.user import User
from participium.models.enums import Role
from participium.repositories.user_repository import UserRepository

pytestmark = pytest.mark.integration

class TestUserRepositoryIntegration:

    def test_add_and_get_by_id(self, db_session):
        """Verifica l'inserimento base e il recupero tramite ID."""
        repo = UserRepository(db_session)
        
        # Setup: Creiamo l'utente con tutti i campi obbligatori
        user = User(
            username="mario.rossi",
            first_name="Mario",
            last_name="Rossi",
            email="mario@example.com",
            password_hash="hashed_pwd_123",
            role=Role.CITIZEN
        )
        
        # Act
        result = repo.add(user)
        db_session.commit()
        
        # Assert
        assert result.id is not None
        
        fetched = repo.get_by_id(result.id)
        assert fetched is not None
        assert fetched.username == "mario.rossi"
        
        # ID inesistente
        assert repo.get_by_id(999) is None

    def test_get_by_various_identifiers(self, db_session):
        """Verifica i metodi di ricerca per email, username o entrambi."""
        repo = UserRepository(db_session)
        
        u1 = User(username="user1", first_name="A", last_name="B", email="uno@test.com", password_hash="hash")
        u2 = User(username="user2", first_name="C", last_name="D", email="due@test.com", password_hash="hash")
        
        db_session.add_all([u1, u2])
        db_session.commit()

        # Test get_by_email
        assert repo.get_by_email("uno@test.com").id == u1.id
        assert repo.get_by_email("fake@test.com") is None

        # Test get_by_username
        assert repo.get_by_username("user2").id == u2.id
        assert repo.get_by_username("fake_user") is None

        # Test get_by_username_or_email
        assert repo.get_by_username_or_email("user1").id == u1.id        # Trova per username
        assert repo.get_by_username_or_email("due@test.com").id == u2.id # Trova per email
        assert repo.get_by_username_or_email("missing") is None          # Non trova nulla

    def test_list_all_ordering(self, db_session):
        """Verifica che list_all() estragga tutti gli utenti in ordine cronologico inverso (DESC)."""
        repo = UserRepository(db_session)
        base = datetime.now()
        
        # Setup: l'utente "vecchio" è stato creato un giorno fa, il "nuovo" un giorno dopo
        u_old = User(username="old", first_name="O", last_name="O", email="old@test.com", password_hash="x", created_at=base - timedelta(days=1))
        u_new = User(username="new", first_name="N", last_name="N", email="new@test.com", password_hash="x", created_at=base + timedelta(days=1))
        
        db_session.add_all([u_old, u_new])
        db_session.commit()

        # Act
        users = repo.list_all()
        
        # Assert
        assert len(users) == 2
        # Essendo ordinati in DESC (dal più recente), "new" deve essere il primo!
        assert users[0].username == "new"
        assert users[1].username == "old"

    def test_delete(self, db_session):
        """Verifica che l'eliminazione fisica dell'utente funzioni."""
        repo = UserRepository(db_session)
        
        user_to_delete = User(username="del_me", first_name="D", last_name="D", email="del@test.com", password_hash="x")
        db_session.add(user_to_delete)
        db_session.commit()
        
        # Verifichiamo che esista
        assert repo.get_by_id(user_to_delete.id) is not None
        
        # Act: lo cancelliamo
        repo.delete(user_to_delete)
        db_session.commit()
        
        # Assert: non c'è più
        assert repo.get_by_id(user_to_delete.id) is None