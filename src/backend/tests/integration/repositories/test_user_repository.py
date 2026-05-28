import pytest
from datetime import datetime, timedelta

from participium.models.user import User
from participium.models.enums import Role
from participium.repositories.user_repository import UserRepository

pytestmark = pytest.mark.integration


class TestUserRepositoryIntegration:

    def test_add_and_get_by_id(self, session):
        repo = UserRepository(session)

        user = User(
            username="mario.rossi",
            first_name="Mario",
            last_name="Rossi",
            email="mario@example.com",
            password_hash="hashed_pwd_123",
            role=Role.CITIZEN,
        )

        result = repo.add(user)
        session.commit()

        assert result.id is not None

        fetched = repo.get_by_id(result.id)
        assert fetched is not None
        assert fetched.username == "mario.rossi"

        assert repo.get_by_id(999) is None

    def test_get_by_various_identifiers(self, session):
        repo = UserRepository(session)

        u1 = User(
            username="user1",
            first_name="A",
            last_name="B",
            email="uno@test.com",
            password_hash="hash",
        )
        u2 = User(
            username="user2",
            first_name="C",
            last_name="D",
            email="due@test.com",
            password_hash="hash",
        )

        session.add_all([u1, u2])
        session.commit()

        assert repo.get_by_email("uno@test.com").id == u1.id
        assert repo.get_by_email("fake@test.com") is None

        assert repo.get_by_username("user2").id == u2.id
        assert repo.get_by_username("fake_user") is None

        assert repo.get_by_username_or_email("user1").id == u1.id
        assert repo.get_by_username_or_email("due@test.com").id == u2.id
        assert repo.get_by_username_or_email("missing") is None

    def test_list_all_ordering(self, session):
        repo = UserRepository(session)
        base = datetime.now()

        u_old = User(
            username="old",
            first_name="O",
            last_name="O",
            email="old@test.com",
            password_hash="x",
            created_at=base - timedelta(days=1),
        )
        u_new = User(
            username="new",
            first_name="N",
            last_name="N",
            email="new@test.com",
            password_hash="x",
            created_at=base + timedelta(days=1),
        )

        session.add_all([u_old, u_new])
        session.commit()

        users = repo.list_all()

        assert len(users) == 2
        assert users[0].username == "new"
        assert users[1].username == "old"

    def test_delete(self, session):
        repo = UserRepository(session)

        user_to_delete = User(
            username="del_me",
            first_name="D",
            last_name="D",
            email="del@test.com",
            password_hash="x",
        )
        session.add(user_to_delete)
        session.commit()

        assert repo.get_by_id(user_to_delete.id) is not None

        repo.delete(user_to_delete)
        session.commit()

        assert repo.get_by_id(user_to_delete.id) is None