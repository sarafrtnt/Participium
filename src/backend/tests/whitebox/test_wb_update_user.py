from __future__ import annotations
 
import pytest
 
pytestmark = pytest.mark.whitebox
 
from unittest.mock import Mock
 
from participium.database.session import Session
from participium.repositories.user_repository import UserRepository
from participium.models.user import User
from participium.models.enums import Role
from participium.core.exceptions import ValidationError
from participium.services.user_service import UserService
 
 
# ---------------------------------------------------------------------------
# Helper factory
# ---------------------------------------------------------------------------
 
def _user(
    *,
    id: int,
    username: str,
    email: str,
    role: Role = Role.CITIZEN,
    category_id: int | None = None,
) -> User:
    return User(
        id=id,
        username=username,
        email=email,
        role=role,
        is_active=True,
        email_notifications_enabled=True,
        first_name="Original",
        last_name="User",
        category_id=category_id,   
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
        "session": session,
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
    ({"username": "luca"},               "username", "Username already in use."),   # TC-01
    ({"email": "duplicata@test.it"},     "email",    "Email already in use."),      # TC-02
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
            "username":                       "new.mario",
            "email":                          "new@test.it",
            "last_name":                      123,
            "is_active":                      False,
            "email_notifications_enabled":    True,
            "role":                           "admin",
            "category_id":                    10,
        },
        {
            "username":                       "new.mario",
            "email":                          "new@test.it",
            "last_name":                      123,
            "is_active":                      False,
            "email_notifications_enabled":    True,
            "role":                           Role.ADMIN,
            "category_id":                    10,   # FIX: verifica category_id
        },
        Mock(id=10),
    ),
 
    # TC-04: Risoluzione Categoria Fallita
    (
        {"role": "op", "category_id": 99},
        {"category_id": None},
        None,
    ),
 
    # TC-05: Payload Minimale
    
    (
        {"username": "mario.super"},
        {"username": "mario.super", "first_name": "Original", "role": Role.CITIZEN},
        None,
    ),
 
    # TC-08: Solo Category ID
    
    (
        {"category_id": 5},
        {"category_id": 5},
        Mock(id=5),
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
    ({"username": "mario"},          "get_by_username"),   # TC-06: C1b=False → corto circuito
    ({"email": "mario@test.it"},     "get_by_email"),      # TC-07: C2b=False → corto circuito
])
def test_identity_bypass(user_mario, payload, method_to_check):
    repo = user_mario["repo"]
 
    getattr(repo, method_to_check).return_value = User(id=99)
 
    user_mario["service"].update_user(user_id=1, payload=payload)
 
    getattr(repo, method_to_check).assert_not_called()