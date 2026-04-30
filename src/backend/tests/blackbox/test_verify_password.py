from __future__ import annotations

from participium.core.security import verify_password
from participium.models.user import User

import pytest

@pytest.fixture
def function_hash(password: str) -> str:
   fix_hash = hash(password)
   return fix_hash

RIGHT_PASSWORD = User(
    id=101,
    username="maria.rossi",
    first_name="Maria",
    last_name="Rossi",
    email="maria.rossi@example.com",
    password_hash="HASHED_PASSWORD_101",
    is_active=True,
    is_email_verified=False,
)

EMPTY_HASH = User(
    id=102,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash="",
    is_active=True,
    is_email_verified=True,
)

INVALID_HASH = User(
    id=102,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash=None,
    is_active=True,
    is_email_verified=True,
)


@pytest.fixture
def seed_verify_password_data() -> None:
    # placeholder
    pass

@pytest.mark.skip(reason="Disabled.")
def test_verify_password_success(seed_verify_password_data: None) -> None:

    password_user =  verify_password("PASSWORD_101", RIGHT_PASSWORD.password_hash)

    assert password_user is True


@pytest.mark.skip(reason="Disabled.")
def test_verify_password_invalid(seed_verify_password_data: None) -> None:

    password_errata = verify_password("passerrata", RIGHT_PASSWORD.password_hash)
    pass_invalida = verify_password("", EMPTY_HASH.password_hash)
    hash_invalido = verify_password("PASSWORD_101", INVALID_HASH.password_hash)
    

    assert password_errata is False
    assert pass_invalida is False
    assert hash_invalido is False


'''
import pytest
@pytest.mark.parametrize(
    "password, password_hash, expected",
    [   # Equivalence classes
        ("esempiopassw", function_hash("esempiopassw"), True),
        ("passerrata", function_hash("esempiopassw"), False),
        # Boundary = password
        ("", function_hash(""), False),
        # Boundary = password_hash
        ("", None, False),
    ],
)

def test_verify_password(password, password_hash, expected):
    assert verify_password(password, password_hash) == expected
'''
