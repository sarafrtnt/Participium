
"""
Test e2e per le route di autenticazione.
 
Coprono:
  POST /api/v1/auth/register
  GET  /api/v1/auth/verify/<token>
  POST /api/v1/auth/login
  POST /api/v1/auth/logout
"""
from __future__ import annotations
 
import pytest
 
pytestmark = pytest.mark.e2e
 
 
# ===========================================================================
# POST /api/v1/auth/register
# ===========================================================================
 
class TestRegister:
 
    def test_register_returns_201_and_user(self, client):
        response = client.post("/api/v1/auth/register", json={
            "username": "newcitizen",
            "first_name": "Anna",
            "last_name": "Bianchi",
            "email": "anna@test.com",
            "password": "secret123",
        })
        assert response.status_code == 201
        data = response.get_json()
        assert data["user"]["username"] == "newcitizen"
        assert data["user"]["role"] == "citizen"
 
    def test_register_exposes_verification_url(self, client):
        response = client.post("/api/v1/auth/register", json={
            "username": "verifyuser",
            "first_name": "V",
            "last_name": "U",
            "email": "verify@test.com",
            "password": "secret123",
        })
        data = response.get_json()
        assert "verification_url" in data
        assert "/auth/verify/" in data["verification_url"]
 
    def test_register_fails_if_username_taken(self, client):
        response = client.post("/api/v1/auth/register", json={
            "username": "citizen",  # già creato dal seed
            "first_name": "X",
            "last_name": "Y",
            "email": "unique@test.com",
            "password": "secret123",
        })
        assert response.status_code == 400
        assert "error" in response.get_json()
 
    def test_register_fails_if_email_taken(self, client):
        response = client.post("/api/v1/auth/register", json={
            "username": "uniqueuser",
            "first_name": "X",
            "last_name": "Y",
            "email": "citizen@example.com",  # già nel seed
            "password": "secret123",
        })
        assert response.status_code == 400
 
    def test_register_fails_if_required_field_missing(self, client):
        response = client.post("/api/v1/auth/register", json={
            "username": "incomplete",
            "email": "inc@test.com",
            "password": "secret123",
            # first_name e last_name mancanti
        })
        assert response.status_code == 400
 
 
# ===========================================================================
# GET /api/v1/auth/verify/<token>
# ===========================================================================
 
class TestVerifyEmail:
 
    def test_verify_valid_token(self, client):
        # Registra un nuovo utente e recupera il token dalla risposta
        reg = client.post("/api/v1/auth/register", json={
            "username": "toverify",
            "first_name": "T",
            "last_name": "V",
            "email": "toverify@test.com",
            "password": "secret123",
        })
        verification_url = reg.get_json()["verification_url"]
        token = verification_url.split("/")[-1]
 
        response = client.get(f"/api/v1/auth/verify/{token}")
        assert response.status_code == 200
        data = response.get_json()
        assert data["user"]["is_email_verified"] is True
 
    def test_verify_invalid_token_returns_400(self, client):
        response = client.get("/api/v1/auth/verify/invalid-token-xyz")
        assert response.status_code == 400
 
    def test_verify_token_cannot_be_used_twice(self, client):
        reg = client.post("/api/v1/auth/register", json={
            "username": "doubleverify",
            "first_name": "D",
            "last_name": "V",
            "email": "doubleverify@test.com",
            "password": "secret123",
        })
        token = reg.get_json()["verification_url"].split("/")[-1]
 
        client.get(f"/api/v1/auth/verify/{token}")
        response = client.get(f"/api/v1/auth/verify/{token}")
        assert response.status_code == 400
 
 
# ===========================================================================
# POST /api/v1/auth/login
# ===========================================================================
 
class TestLogin:
 
    def test_login_with_email_returns_200(self, client):
        response = client.post("/api/v1/auth/login", json={
            "identifier": "citizen@example.com",
            "password": "Citizen123!",
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data["user"]["email"] == "citizen@example.com"
        assert "message" in data
 
    def test_login_with_username_returns_200(self, client):
        response = client.post("/api/v1/auth/login", json={
            "identifier": "citizen",
            "password": "Citizen123!",
        })
        assert response.status_code == 200
 
    def test_login_wrong_password_returns_401(self, client):
        response = client.post("/api/v1/auth/login", json={
            "identifier": "citizen@example.com",
            "password": "wrongpassword",
        })
        assert response.status_code == 401
 
    def test_login_unknown_user_returns_401(self, client):
        response = client.post("/api/v1/auth/login", json={
            "identifier": "ghost@test.com",
            "password": "secret",
        })
        assert response.status_code == 401
 
    def test_login_unverified_email_returns_401(self, client):
        # Registra senza verificare
        client.post("/api/v1/auth/register", json={
            "username": "unverified",
            "first_name": "U",
            "last_name": "V",
            "email": "unverified@test.com",
            "password": "secret123",
        })
        response = client.post("/api/v1/auth/login", json={
            "identifier": "unverified@test.com",
            "password": "secret123",
        })
        assert response.status_code == 401
 
 
# ===========================================================================
# POST /api/v1/auth/logout
# ===========================================================================
 
class TestLogout:
 
    def test_logout_returns_200(self, auth_client_citizen):
        response = auth_client_citizen.post("/api/v1/auth/logout")
        assert response.status_code == 200
        assert "message" in response.get_json()
 
    def test_after_logout_me_returns_401(self, auth_client_citizen):
        auth_client_citizen.post("/api/v1/auth/logout")
        response = auth_client_citizen.get("/api/v1/users/me")
        assert response.status_code == 401
 
    def test_logout_without_session_still_returns_200(self, client):
        # Il logout è idempotente: funziona anche senza sessione attiva
        response = client.post("/api/v1/auth/logout")
        assert response.status_code == 200