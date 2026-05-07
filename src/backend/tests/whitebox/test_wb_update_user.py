from __future__ import annotations

import pytest

from participium.services.user_service import UserService


pytestmark = pytest.mark.whitebox


# Structural tests for UserService.update_user belong here.
# The current runnable smoke check is kept in test_wb_task06_smoke.py.

from unittest.mock import Mock

from participium.database.session import Session 
from participium.repositories.user_repository import UserRepository
from participium.services.user_service import UserService
from participium.models.user import User
from participium.models.enums import Role
from participium.core.exceptions import ValidationError

def _user(*, id: int, username: str, email: str, role: Role = Role.CITIZEN) -> User:
    return User(
        id=id,
        username=username,
        email=email,
        role=role,
        is_active=True,
        email_notifications_enabled=True,
        first_name="Original",
        last_name="User"
    )


@pytest.fixture
def user_service_bundle() -> dict[str, object]:
    session = Mock(spec=Session) 
    repo = Mock(spec=UserRepository) 
    service = UserService(session=session, user_repository=repo)
    
    service.get_user = Mock()
    service._parse_role = Mock()
    service._resolve_operator_category = Mock()
    
    return {
        "service": service, 
        "repo": repo, 
        "session": session
    }

@pytest.fixture
def user_mario(user_service_bundle):
    user = _user(id=1, username="mario", email="mario@test.it")
    user_service_bundle["service"].get_user.return_value = user
    user_service_bundle["user"] = user
    
    user_service_bundle["repo"].get_by_username.return_value = None
    user_service_bundle["repo"].get_by_email.return_value = None
    
    return user_service_bundle


@pytest.mark.parametrize("payload, conflict_side, expected_msg", [
    ({"username": "luca"}, "username", "Username already in use."), # TC-01
    ({"email": "duplicata@test.it"}, "email", "Email already in use."), # TC-02
])
def test_validation_conflicts(user_mario, payload, conflict_side, expected_msg):
    repo = user_mario["repo"]
    if conflict_side == "username":
        repo.get_by_username.return_value = User(id=99)
    else:
        repo.get_by_email.return_value = User(id=99)

    with pytest.raises(ValidationError) as exc:
        user_mario["service"].update_user(user_id=1, payload=payload)
    
    assert str(exc.value) == expected_msg
    user_mario["session"].commit.assert_not_called()


@pytest.mark.parametrize("payload, expected_values, category_mock_return", [
    # TC-03: Update Completo 
    (
        {
            "username": "new.mario", 
            "email": "new@test.it", 
            "last_name": 123, 
            "is_active": False, 
            "email_notifications_enabled": True,
            "role": "admin"
        },
        {
            "username": "new.mario", 
            "email": "new@test.it", 
            "last_name": 123, 
            "is_active": False, 
            "email_notifications_enabled": True,
            "role": Role.ADMIN
        },
        Mock(id=10)
    ),
    # TC-04: Risoluzione Categoria Fallita 
    (
        {"role": "op", "category_id": 99},
        {"category_id": None},
        None
    ),
    # TC-05: Payload Minimale 
    (
        {"username": "mario.super"}, 
        {"username": "mario.super", "first_name": "Original", "role": Role.CITIZEN}, 
        None
    ),
    # TC-08: Solo Category ID 
    (
        {"category_id": 5},
        {"category_id": 5},
        Mock(id=5)
    ),
])
def test_successful_updates(user_mario, payload, expected_values, category_mock_return):
    service = user_mario["service"]
    
    service._parse_role.return_value = expected_values.get("role", Role.CITIZEN)
    service._resolve_operator_category.return_value = category_mock_return

    result = service.update_user(user_id=1, payload=payload)

    for attr, val in expected_values.items():
        assert getattr(result, attr) == val
    
    user_mario["session"].commit.assert_called_once()


@pytest.mark.parametrize("payload, method_to_check", [
    ({"username": "mario"}, "get_by_username"), # TC-06: Username non è cambiato
    ({"email": "mario@test.it"}, "get_by_email"), # TC-07: Email non è cambiata
])
def test_identity_bypass(user_mario, payload, method_to_check):
    repo = user_mario["repo"]
    
    getattr(repo, method_to_check).return_value = User(id=99)
    
    user_mario["service"].update_user(user_id=1, payload=payload)
    
    getattr(repo, method_to_check).assert_not_called()