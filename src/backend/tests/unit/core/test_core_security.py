from __future__ import annotations

from participium.core.security import generate_token, hash_password


def test_hash_password_returns_non_empty_string_different_from_plaintext():
    password = "password123"

    password_hash = hash_password(password)

    assert isinstance(password_hash, str)
    assert password_hash
    assert password_hash != password


def test_hash_password_generates_different_hashes_for_same_password():
    password = "password123"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash


def test_generate_token_returns_non_empty_string():
    token = generate_token()

    assert isinstance(token, str)
    assert token


def test_generate_token_generates_different_values():
    first_token = generate_token()
    second_token = generate_token()

    assert first_token != second_token


def test_generate_token_length_depends_on_parameter():
    short_token = generate_token(8)
    long_token = generate_token(32)

    assert len(long_token) > len(short_token)