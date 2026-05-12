from __future__ import annotations

import pytest
from participium.core.security import verify_password, hash_password



RIGHT_PASSWORD_HASH = hash_password("corretta")
INVALID_HASH = "INVALID"

# Tests

# TC8-1
def test_verify_password_success() -> None:
    result = verify_password("corretta", RIGHT_PASSWORD_HASH)
    assert result is True


# TC8-2
def test_verify_password_wrong_password() -> None:
    result = verify_password("errata", RIGHT_PASSWORD_HASH)
    assert result is False


# TC8-3
def test_verify_password_empty_password() -> None:
    result = verify_password("", RIGHT_PASSWORD_HASH)
    assert result is False


# TC8-4
def test_verify_password_invalid_hash() -> None:
    result = verify_password("corretta", INVALID_HASH)
    assert result is False