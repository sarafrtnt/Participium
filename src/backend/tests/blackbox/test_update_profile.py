from __future__ import annotations

from participium.services.user_service import UserService
import pytest
from participium.models.user import User
from participium.core.exceptions import ValidationError
from werkzeug.datastructures import FileStorage 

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
def seed_user_data():
    """Stub per la preparazione del database/stato del sistema."""
    pass

# TC-01

def test_update_profile_full_success(seed_user_data, user1):
    service = UserService()
    test_pic = FileStorage(filename="av.png", content_type="image/png")

    updated_user = service.update_profile(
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
    assert updated_user.profile_picture.filename == "av.png"

# TC-02

def test_update_profile_partial(seed_user_data, user1):
    service = UserService()
    updated_user = service.update_profile(user=user1, first_name="SoloNome")

    assert isinstance(updated_user, User)
    assert updated_user.id == user1.id
    assert updated_user.username == user1.username
    assert updated_user.last_name == user1.last_name
    assert updated_user.email == user1.email
    assert updated_user.first_name == "SoloNome"

# TC-03

def test_update_profile_conflict(seed_user_data, user1, user2):
    service = UserService()
    with pytest.raises(ValidationError):
        service.update_profile(user=user1, username="user2.preso")

# TC-04

def test_update_profile_no_changes(seed_user_data, user1):
    service = UserService()
    updated_user = service.update_profile(user=user1)

    assert isinstance(updated_user, User) 
    assert updated_user.id == user1.id
    assert updated_user.username == user1.username
    assert updated_user.first_name == user1.first_name
    assert updated_user.last_name == user1.last_name
    assert updated_user.email == user1.email

# TC-05

def test_update_profile_same_username(seed_user_data, user1):
    service = UserService()
    updated_user = service.update_profile(user=user1, username="user.originale")
    assert isinstance(updated_user, User)
    assert updated_user.username == user1.username 
    assert updated_user.id == user1.id
    assert updated_user.first_name == user1.first_name

# TC-06
def test_update_profile_invalid_empty_username(seed_user_data, user1):
    service = UserService()
    with pytest.raises(ValidationError):
        service.update_profile(user=user1, username="")

# TC-08

def test_update_profile_invalid_blank_username(seed_user_data, user1):
    service = UserService()
    with pytest.raises(ValidationError):
        service.update_profile(user=user1, username="   ")

# TC-07

def test_update_profile_notifs_and_pic(seed_user_data, user1):
    service = UserService()
    test_pic = FileStorage(filename="new.jpg")

    updated_user = service.update_profile(
        user=user1,
        email_notifications_enabled=False,
        profile_picture=test_pic
    )

    assert isinstance(updated_user, User)
    assert updated_user.id == user1.id
    assert updated_user.email_notifications_enabled is False
    assert updated_user.profile_picture.filename == "new.jpg"
    assert updated_user.username == user1.username 
    assert updated_user.first_name == user1.first_name
    assert updated_user.last_name == user1.last_name