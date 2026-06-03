from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.controllers.auth_controller import AuthController


@pytest.fixture
def auth_service():
    return MagicMock()


@pytest.fixture
def controller(auth_service):
    return AuthController(auth_service=auth_service)


def test_register_delegates_to_auth_service(controller, auth_service):
    payload = {
        "email": "test@studenti.polito.it",
        "password": "password123",
    }
    base_url = "https://test.it/verify"
    expected_user = MagicMock()
    auth_service.register_user.return_value = (expected_user, "token_segreto")

    user_result, token_result = controller.register(
        payload,
        verification_base_url=base_url,
    )

    assert user_result == expected_user
    assert token_result == "token_segreto"
    auth_service.register_user.assert_called_once_with(payload, base_url)


def test_register_without_base_url_delegates_none(controller, auth_service):
    payload = {
        "email": "test@studenti.polito.it",
        "password": "password123",
    }
    expected_user = MagicMock()
    auth_service.register_user.return_value = (expected_user, None)

    user_result, token_result = controller.register(payload)

    assert user_result == expected_user
    assert token_result is None
    auth_service.register_user.assert_called_once_with(payload, None)


def test_verify_email_delegates_to_auth_service(controller, auth_service):
    token = "abc-123-token"
    expected_user = MagicMock()
    auth_service.verify_email.return_value = expected_user

    result = controller.verify_email(token)

    assert result == expected_user
    auth_service.verify_email.assert_called_once_with(token)


def test_login_delegates_to_auth_service(controller, auth_service):
    identifier = "s355009"
    password = "super_password"
    expected_user = MagicMock()
    auth_service.authenticate.return_value = expected_user

    result = controller.login(identifier, password)

    assert result == expected_user
    auth_service.authenticate.assert_called_once_with(identifier, password)