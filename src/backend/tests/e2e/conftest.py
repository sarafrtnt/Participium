"""
conftest.py — infrastruttura condivisa per i test e2e.
 
Problema risolto: ogni fixture auth_client_* dipende da `client` che dipende
da `app`. Poiché `app` è function-scoped, due fixture auth_client_* diverse
nello stesso test riceverebbero app/DB distinti — rendendo impossibile
confrontare permessi tra ruoli sugli stessi dati.
 
Soluzione: tutte le fixture auth_client_* dipendono dalla STESSA istanza
di `client`, che a sua volta dipende dalla stessa `app`. In questo modo
tutti i client condividono un unico database per test.
 
I test che confrontano permessi tra ruoli diversi usano un solo client
e fanno login/logout manualmente tramite l'helper `login_as`.
"""
from __future__ import annotations
 
import os
from pathlib import Path
 
import pytest
 
from participium.config.settings import Settings
from participium.database import close_connection, get_session
 
 
# ---------------------------------------------------------------------------
# Configurazione ambiente — prima di tutto
# ---------------------------------------------------------------------------
 
def pytest_configure(config):
    """
    Forza DATABASE_URL a SQLite in-memory prima che qualsiasi fixture venga
    eseguita. Assegnazione diretta per sovrascrivere qualunque valore
    proveniente da CI/CD, .env o configurazioni IDE.
    """
    os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
 
 
# ---------------------------------------------------------------------------
# Settings minimi per i test
# ---------------------------------------------------------------------------
 
def _test_settings(tmp_path: Path) -> Settings:
    """
    Costruisce Settings completamente in memoria.
    - auto_init_db=True: crea schema + seed automaticamente
    - bootstrap_demo_data=True: citizen/operator/admin già pronti
    - expose_verification_links=True: token di verifica nella risposta
    - mail_backend="console": nessuna email reale
    """
    return Settings(
        app_name="participium-test",
        secret_key="test-secret-key",
        debug=False,
        frontend_origin="http://localhost:5173",
        host="127.0.0.1",
        port=5050,
        auto_init_db=True,
        bootstrap_reference_data=True,
        bootstrap_demo_data=True,
        mail_backend="console",
        mail_from="noreply@test.local",
        mail_outbox_dir=tmp_path / "outbox",
        smtp_host=None,
        smtp_port=587,
        smtp_username=None,
        smtp_password=None,
        smtp_use_tls=False,
        expose_verification_links=True,
        media_root=tmp_path / "uploads",
        max_content_length=16 * 1024 * 1024,
        instance_path=tmp_path / "instance",
    )
 
 
# ---------------------------------------------------------------------------
# App e client Flask — un'unica app per test
# ---------------------------------------------------------------------------
 
@pytest.fixture
def app(tmp_path):
    """
    Crea un'istanza Flask fresca per ogni test con DB SQLite in-memory.
    tmp_path è isolata per test da pytest.
    """
    from participium.app import create_app
 
    settings = _test_settings(tmp_path)
    application = create_app(settings)
    application.config["TESTING"] = True
 
    yield application
 
    close_connection()
 
 
@pytest.fixture
def client(app):
    """
    Flask test client anonimo. Tutte le fixture auth_client_* derivano
    da questo stesso client per condividere il database dell'app.
    """
    return app.test_client()
 
 
# ---------------------------------------------------------------------------
# Helper di autenticazione
# ---------------------------------------------------------------------------
 
def login_as(client, identifier: str, password: str):
    client.post("/api/v1/auth/logout")

    return client.post(
        "/api/v1/auth/login",
        json={
            "identifier": identifier,
            "password": password
        },
    )
 
 
# ---------------------------------------------------------------------------
# Fixture di autenticazione
#
# IMPORTANTE: tutte dipendono da `client` (non creano un nuovo client).
# In questo modo auth_client_citizen e auth_client_operator nello stesso
# test non possono coesistere — è intenzionale: i test che confrontano
# permessi tra ruoli usano un solo client e login_as() manualmente.
# ---------------------------------------------------------------------------
 
@pytest.fixture
def auth_client_citizen(client):
    """Client autenticato come CITIZEN (citizen@example.com)."""
    login_as(client, "citizen@example.com", "Citizen123!")
    return client
 
 
@pytest.fixture
def auth_client_operator(client):
    """Client autenticato come OPERATOR (operator@example.com)."""
    login_as(client, "operator@example.com", "Operator123!")
    return client
 
 
@pytest.fixture
def auth_client_admin(client):
    """Client autenticato come ADMIN (admin@example.com)."""
    login_as(client, "admin@example.com", "Admin123!")
    return client
 
 
# ---------------------------------------------------------------------------
# Sessione DB diretta — per test che pre-caricano dati
# ---------------------------------------------------------------------------
 
@pytest.fixture
def db_session(app):
    """
    Sessione SQLAlchemy nell'app context per pre-caricare dati nel DB
    prima di chiamare le route.
    """
    with app.app_context():
        yield get_session()
 