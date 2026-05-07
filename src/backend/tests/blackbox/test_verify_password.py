from __future__ import annotations

from participium.core.security import *
from participium.models.user import User

import pytest


RIGHT_PASSWORD = User(
    id=101,
    username="maria.rossi",
    first_name="Maria",
    last_name="Rossi",
    email="maria.rossi@example.com",
    password_hash=hash_password("corretta"),
    is_active=True,
    is_email_verified=False,
)

EMPTY_HASH = User(
    id=102,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash=hash_password(""),
    is_active=True,
    is_email_verified=True,
)

INVALID_HASH = User(
    id=102,
    username="luca.bianchi",
    first_name="Luca",
    last_name="Bianchi",
    email="luca.bianchi@example.com",
    password_hash="INVALID",
    is_active=True,
    is_email_verified=True,
)


@pytest.fixture
def seed_verify_password_data() -> None:
    pass

#@pytest.mark.skip(reason="Disabled.")
def test_verify_password_success(seed_verify_password_data: None) -> None:

    password_user =  verify_password("corretta", RIGHT_PASSWORD.password_hash)

    assert password_user is True


#@pytest.mark.skip(reason="Disabled.")
def test_verify_password_invalid(seed_verify_password_data: None) -> None:

    password_errata = verify_password("errata", RIGHT_PASSWORD.password_hash)
    pass_invalida = verify_password("", INVALID_HASH.password_hash)
    hash_invalido = verify_password("corretta", INVALID_HASH.password_hash)
    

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
