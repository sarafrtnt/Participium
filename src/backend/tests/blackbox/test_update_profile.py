from __future__ import annotations

import io
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import MagicMock
from werkzeug.datastructures import FileStorage

from participium.core.exceptions import ValidationError
from participium.core.security import hash_password
from participium.models.base import Base
from participium.models.user import User
from participium.repositories.user_repository import UserRepository
from participium.repositories.category_repository import CategoryRepository
from participium.repositories.token_repository import TokenRepository
from participium.repositories.notification_repository import NotificationRepository
from participium.services.user_service import UserService



def make_file(filename: str = "avatar.png",
              content_type: str = "image/png") -> FileStorage:
    return FileStorage(
        stream=io.BytesIO(b"fake-image-bytes"),
        filename=filename,
        content_type=content_type,
    )


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(
        bind=engine, autoflush=False, expire_on_commit=False
    )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


@pytest.fixture
def seeded_users(session):
    pwd_hash = hash_password("password123")
    users = {
        "user1": User(
            username="user.originale",
            first_name="Old",
            last_name="Name",
            email="user1@example.com",
            password_hash=pwd_hash,
            is_active=True,
            is_email_verified=True,
            email_notifications_enabled=True,
        ),
        "user2": User(
            username="user2.preso",
            first_name="Luca",
            last_name="Verdi",
            email="user2@example.com",
            password_hash=pwd_hash,
            is_active=True,
            is_email_verified=True,
            email_notifications_enabled=True,
        ),
    }
    session.add_all(users.values())
    session.commit()
    return users


@pytest.fixture
def mock_storage():
    storage = MagicMock()
    storage.save.return_value = "path/to/avatar.png"  
    return storage


@pytest.fixture
def user_service(session, seeded_users, mock_storage):
    return UserService(
        session=session,
        user_repository=UserRepository(session),
        category_repository=CategoryRepository(session),
        token_repository=TokenRepository(session),
        notification_repository=NotificationRepository(session),
        storage_service=mock_storage,
    )



def test_update_profile_full_success(user_service, seeded_users, mock_storage):
    mock_storage.save.return_value = "path/to/av.png"
    user1 = seeded_users["user1"]

    updated = user_service.update_profile(
        user=user1,
        username="nuovo.nome",
        first_name="Mario",
        last_name="Rossi",
        email_notifications_enabled=True,
        profile_picture=make_file("av.png"),
    )

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.username == "nuovo.nome"
    assert updated.first_name == "Mario"
    assert updated.last_name == "Rossi"
    assert updated.email_notifications_enabled is True
    assert updated.profile_picture_path == "path/to/av.png"



def test_update_profile_partial(user_service, seeded_users):
    user1 = seeded_users["user1"]

    updated = user_service.update_profile(user=user1, first_name="SoloNome")

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.first_name == "SoloNome"
    assert updated.username == "user.originale"  
    assert updated.last_name == "Name"           
    assert updated.email == "user1@example.com"  



def test_update_profile_username_conflict_raises(user_service, seeded_users):
    user1 = seeded_users["user1"]

    with pytest.raises(ValidationError):
        user_service.update_profile(
            user=user1,
            username="user2.preso",
        )



def test_update_profile_no_changes(user_service, seeded_users):
    user1 = seeded_users["user1"]

    updated = user_service.update_profile(user=user1)

    assert isinstance(updated, User)
    assert updated.id == user1.id
    assert updated.username == "user.originale"
    assert updated.first_name == "Old"
    assert updated.last_name == "Name"



def test_update_profile_same_username_no_conflict(user_service, seeded_users):
    user1 = seeded_users["user1"]

    updated = user_service.update_profile(user=user1, username="user.originale")

    assert isinstance(updated, User)
    assert updated.username == "user.originale"
    assert updated.id == user1.id



def test_update_profile_empty_username_raises(user_service, seeded_users):
    with pytest.raises(ValidationError):
        user_service.update_profile(user=seeded_users["user1"], username="")



def test_update_profile_blank_username_raises(user_service, seeded_users):
    with pytest.raises(ValidationError):
        user_service.update_profile(user=seeded_users["user1"], username="   ")



def test_update_profile_notifications_and_picture(
    user_service, seeded_users, mock_storage
):
    mock_storage.save.return_value = "path/to/new.jpg"
    user1 = seeded_users["user1"]

    updated = user_service.update_profile(
        user=user1,
        email_notifications_enabled=False,
        profile_picture=make_file("new.jpg", "image/jpeg"),
    )

    assert updated.email_notifications_enabled is False
    assert updated.profile_picture_path == "path/to/new.jpg"
    assert updated.username == "user.originale"  