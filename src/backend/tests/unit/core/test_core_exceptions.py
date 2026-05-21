from __future__ import annotations

from participium.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    DomainError,
    NotFoundError,
    ValidationError,
)


def test_domain_error_default_status_code():
    error = DomainError("Generic error")

    assert isinstance(error, Exception)
    assert error.status_code == 400
    assert str(error) == "Generic error"


def test_domain_error_custom_status_code():
    error = DomainError("Custom error", status_code=418)

    assert error.status_code == 418
    assert str(error) == "Custom error"


def test_validation_error_is_domain_error():
    error = ValidationError("Invalid data")

    assert isinstance(error, DomainError)
    assert error.status_code == 400
    assert str(error) == "Invalid data"


def test_authentication_error_is_domain_error():
    error = AuthenticationError("Authentication required")

    assert isinstance(error, DomainError)
    assert error.status_code == 401
    assert str(error) == "Authentication required"


def test_authorization_error_is_domain_error():
    error = AuthorizationError("Forbidden")

    assert isinstance(error, DomainError)
    assert error.status_code == 403
    assert str(error) == "Forbidden"


def test_not_found_error_is_domain_error():
    error = NotFoundError("Not found")

    assert isinstance(error, DomainError)
    assert error.status_code == 404
    assert str(error) == "Not found"