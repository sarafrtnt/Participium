from __future__ import annotations

import pytest
from werkzeug.datastructures import FileStorage

from participium.core.exceptions import ValidationError
from participium.models.user import User
from participium.services.user_service import UserService


# Fake Infrastructure

class FakeUserRepo:
    def __init__(self, users):
        self.users = users

    def get_by_username(self, username: str):
        return next((user for user in self.users if user.username == username), None)


class FakeSession:
    def __init__(self):
        self.committed = False

    def commit(self):
        self.committed = True


class FakeStorageService:
    def __init__(self):
        self.saved_files = []

    def save(self, file):
        self.saved_files.append(file)
        return f"path/{file.filename}"


# Fixtures

@pytest.fixture
def user1():
    return User(
        id=1,
        username="user.originale",
        first_name="Old",
        last_name="Name",
        email="user1@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
        profile_picture_path=None,
    )


@pytest.fixture
def user2():
    return User(
        id=2,
        username="user2.preso",
        first_name="Luca",
        last_name="Verdi",
        email="user2@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
        profile_picture_path=None,
    )


@pytest.fixture
def service(user1, user2):
    session = FakeSession()
    storage = FakeStorageService()
    repo = FakeUserRepo([user1, user2])

    service = UserService(
        session=session,
        user_repository=repo,
        category_repository=None,
        token_repository=None,
        notification_repository=None,
        storage_service=storage,
    )

    service.fake_session = session
    service.fake_storage = storage

    return service


# Tests

# TC10-01
def test_update_profile_full_success(service, user1):
    file = FileStorage(filename="av.png")

    updated = service.update_profile(
        user=user1,
        username="nuovo.nome",
        first_name="Mario",
        last_name="Rossi",
        email_notifications_enabled=True,
        profile_picture=file,
    )

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.username == "nuovo.nome"
    assert updated.first_name == "Mario"
    assert updated.last_name == "Rossi"
    assert updated.email_notifications_enabled is True
    assert updated.profile_picture_path == "path/av.png"
    assert service.fake_session.committed is True


# TC10-02
def test_update_profile_partial_first_name(service, user1):
    updated = service.update_profile(
        user=user1,
        first_name="SoloNome",
    )

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.first_name == "SoloNome"
    assert updated.username == "user.originale"
    assert updated.last_name == "Name"
    assert updated.email_notifications_enabled is True
    assert updated.profile_picture_path is None
    assert service.fake_session.committed is True


# TC10-03
def test_update_profile_username_conflict_raises(service, user1):
    with pytest.raises(ValidationError):
        service.update_profile(
            user=user1,
            username="user2.preso",
        )


# TC10-04
def test_update_profile_no_changes(service, user1):
    updated = service.update_profile(user=user1)

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.username == "user.originale"
    assert updated.first_name == "Old"
    assert updated.last_name == "Name"
    assert updated.email_notifications_enabled is True
    assert updated.profile_picture_path is None
    assert service.fake_session.committed is True


# TC10-05
def test_update_profile_same_username_no_conflict(service, user1):
    updated = service.update_profile(
        user=user1,
        username="user.originale",
    )

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.username == "user.originale"
    assert service.fake_session.committed is True


# TC10-06
def test_update_profile_empty_username_ignored(service, user1):
    updated = service.update_profile(
        user=user1,
        username="",
    )

    assert isinstance(updated, User)
    assert updated.username == "user.originale"
    assert service.fake_session.committed is True


# TC10-07
def test_update_profile_whitespace_username_saved_as_empty_string(service, user1):
    updated = service.update_profile(
        user=user1,
        username="   ",
    )

    assert isinstance(updated, User)
    assert updated.username == ""
    assert service.fake_session.committed is True


# TC10-08
def test_update_profile_notifications_and_picture(service, user1):
    file = FileStorage(filename="new.jpg")

    updated = service.update_profile(
        user=user1,
        email_notifications_enabled=False,
        profile_picture=file,
    )

    assert isinstance(updated, User)
    assert updated.email_notifications_enabled is False
    assert updated.profile_picture_path == "path/new.jpg"
    assert updated.username == "user.originale"
    assert service.fake_session.committed is True


# TCB10-01
def test_update_profile_picture_without_filename_ignored(service, user1):
    file = FileStorage(filename="")

    updated = service.update_profile(
        user=user1,
        profile_picture=file,
    )

    assert isinstance(updated, User)
    assert updated.profile_picture_path is None
    assert service.fake_storage.saved_files == []
    assert service.fake_session.committed is True