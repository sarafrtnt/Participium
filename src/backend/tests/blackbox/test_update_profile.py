from __future__ import annotations

from participium.services.user_service import UserService
import pytest
from participium.models.user import User
from participium.core.exceptions import ValidationError
from werkzeug.datastructures import FileStorage 
from unittest.mock import MagicMock
from participium.services.user_service import UserService

# --- FIXTURE DEGLI UTENTI ---
# Uso le fixture per restituire sempre una nuova istanza dell'utente ad ogni test.
# Questo è fondamentale perché update_profile modificherà l'oggetto: 
# se usassi una costante globale, il test TC-01 sporcherebbe l'utente per il TC-02

@pytest.fixture
def user1():
    return User(
        id=104,
        username="user.originale",
        first_name="Old",
        last_name="Name",
        email="user1@example.com",
        password_hash="HASHED_123",
        is_active=True,
        is_email_verified=True
    )

@pytest.fixture
def user2():
    return User(
        id=105,
        username="user2.preso",
        first_name="Luca",
        last_name="Verdi",
        email="user2@example.com",
        password_hash="HASHED_456",
        is_active=True,
        is_email_verified=True
    )



@pytest.fixture
def mock_user_repository(user1, user2):
    repo = MagicMock()
    
    def fake_get_by_username(username: str):
        if not username: 
            return None
        if username.lower() == user2.username.lower(): 
            return user2
        if username.lower() == user1.username.lower(): 
            return user1
        return None

    repo.get_by_username.side_effect = fake_get_by_username
    repo.get_by_identifier.side_effect = fake_get_by_username
    
    return repo

@pytest.fixture
def user_service(mock_user_repository):
    return UserService(
        session=MagicMock(),
        user_repository=mock_user_repository,
        category_repository=MagicMock(),
        token_repository=MagicMock(),
        notification_repository=MagicMock(),
        storage_service=MagicMock() 
    )


# TC-01
def test_update_profile_full_success(user_service, user1):
    user_service.storage_service.save.return_value = "path/to/av.png"
    test_pic = FileStorage(filename="av.png", content_type="image/png")

    updated_user = user_service.update_profile(
        user=user1,
        username="nuovo.nome", 
        first_name="Mario",
        last_name="Rossi",
        email_notifications_enabled=True,
        profile_picture=test_pic
    )
    
    assert isinstance(updated_user, User)
    assert updated_user.id == user1.id
    assert updated_user.username == "nuovo.nome"
    assert updated_user.first_name == "Mario"
    assert updated_user.last_name == "Rossi"
    assert updated_user.email_notifications_enabled is True
    assert updated_user.profile_picture_path == "path/to/av.png"


# TC-02
def test_update_profile_partial(user_service, user1):
    updated_user = user_service.update_profile(user=user1, first_name="SoloNome")

    assert isinstance(updated_user, User)
    assert updated_user.id == user1.id
    assert updated_user.username == "user.originale" 
    assert updated_user.last_name == "Name"          
    assert updated_user.email == user1.email         
    assert updated_user.first_name == "SoloNome"     


# TC-03
def test_update_profile_conflict(user_service, user1):
    with pytest.raises(ValidationError):
        user_service.update_profile(user=user1, username="user2.preso")


# TC-04
def test_update_profile_no_changes(user_service, user1):
    updated_user = user_service.update_profile(user=user1)

    assert isinstance(updated_user, User) 
    assert updated_user.id == user1.id
    assert updated_user.username == "user.originale"
    assert updated_user.first_name == "Old"
    assert updated_user.last_name == "Name"


# TC-05
def test_update_profile_same_username(user_service, user1):
    updated_user = user_service.update_profile(user=user1, username="user.originale")
    
    assert isinstance(updated_user, User)
    assert updated_user.username == "user.originale" 
    assert updated_user.id == user1.id


# TC-06
def test_update_profile_invalid_empty_username(user_service, user1):
    with pytest.raises(ValidationError):
        user_service.update_profile(user=user1, username="")


# TC-08
def test_update_profile_invalid_blank_username(user_service, user1):
    with pytest.raises(ValidationError):
        user_service.update_profile(user=user1, username="   ")


# TC-07

def test_update_profile_notifs_and_pic(user_service, user1):
    user_service.storage_service.save.return_value = "path/to/new.jpg"
    test_pic = FileStorage(filename="new.jpg")

    updated_user = user_service.update_profile(
        user=user1,
        email_notifications_enabled=False,
        profile_picture=test_pic
    )

    assert updated_user.email_notifications_enabled is False
    assert updated_user.profile_picture_path == "path/to/new.jpg"
