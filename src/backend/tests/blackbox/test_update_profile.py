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
        return next((u for u in self.users if u.username == username), None)

    def get_by_id(self, user_id: int):
        return next((u for u in self.users if u.id == user_id), None)


class FakeSession:
    def commit(self):
        pass


class FakeStorageService:
    def save(self, file):
        return f"path/{file.filename}"



# Fixture 

@pytest.fixture
def user1():
    return User(
        id=104,
        username="user.originale",
        first_name="Old",
        last_name="Name",
        email="user1@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )


@pytest.fixture
def user2():
    return User(
        id=105,
        username="user2.preso",
        first_name="Luca",
        last_name="Verdi",
        email="user2@example.com",
        password_hash="HASH",
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )


@pytest.fixture
def service(user1, user2):
    repo = FakeUserRepo([user1, user2])

    return UserService(
        session=FakeSession(),
        user_repository=repo,
        category_repository=None,
        token_repository=None,
        notification_repository=None,
        storage_service=FakeStorageService(),
    )



# Tests


# TC10-01
def test_update_profile_full_success(service, user1):
    file = FileStorage(filename="av.png")

    result = service.update_profile(
        user=user1,
        username="nuovo.nome",
        first_name="Mario",
        last_name="Rossi",
        email_notifications_enabled=True,
        profile_picture=file,
    )

    assert isinstance(result, User)
    assert result.username == "nuovo.nome"
    assert result.first_name == "Mario"
    assert result.last_name == "Rossi"
    assert result.email_notifications_enabled is True
    assert result.profile_picture_path == "path/av.png"


# TC10-02
def test_update_profile_partial(service, user1):
    result = service.update_profile(
        user=user1,
        first_name="SoloNome",
    )

    assert isinstance(result, User)
    assert result.first_name == "SoloNome"
    assert result.username == "user.originale"
    assert result.last_name == "Name"


# TC10-03
def test_update_profile_username_conflict(service, user1):
    with pytest.raises(ValidationError):
        service.update_profile(
            user=user1,
            username="user2.preso",
        )


# TC10-04
def test_update_profile_no_changes(service, user1):
    result = service.update_profile(user=user1)

    assert isinstance(result, User)
    assert result.username == "user.originale"
    assert result.first_name == "Old"
    assert result.last_name == "Name"


# TC10-05
def test_update_profile_same_username(service, user1):
    result = service.update_profile(
        user=user1,
        username="user.originale",
    )

    assert isinstance(result, User)
    assert result.username == "user.originale"


# TC10-06 (comportamento reale: stringa vuota ignorata)
def test_update_profile_empty_username(service, user1):
    result = service.update_profile(
        user=user1,
        username="",
    )

    assert isinstance(result, User)
    assert result.username == "user.originale"


# TC10-07
def test_update_profile_notifications_and_picture(service, user1):
    file = FileStorage(filename="new.jpg")

    result = service.update_profile(
        user=user1,
        email_notifications_enabled=False,
        profile_picture=file,
    )

    assert isinstance(result, User)
    assert result.email_notifications_enabled is False
    assert result.profile_picture_path == "path/new.jpg"


# TC10-08 (comportamento reale: username whitespace viene strip()ato)
def test_update_profile_blank_username(service, user1):
    result = service.update_profile(
        user=user1,
        username="   ",
    )

    assert isinstance(result, User)
    assert result.username == ""


# Boundary value analysis 

# TCB10-1 (boundary: filename vuoto -> immagine ignorata)
def test_update_profile_empty_picture_filename(service, user1):
    file = FileStorage(filename="")

    result = service.update_profile(
        user=user1,
        profile_picture=file,
    )

    assert isinstance(result, User)

    # nessun aggiornamento immagine
    assert result.profile_picture_path is None