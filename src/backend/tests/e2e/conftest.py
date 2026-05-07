import pytest
from flask.testing import FlaskClient

from participium import create_app
from participium.database import close_connection, get_session

@pytest.fixture(scope="session", autouse=True)
def setup_e2e_environment(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    monkeypatch.setenv("AUTO_INIT_DB", "true")
    monkeypatch.setenv("BOOTSTRAP_REFERENCE_DATA", "false")
    monkeypatch.setenv("BOOTSTRAP_DEMO_DATA", "false")

@pytest.fixture(scope="session")
def app():
    application = create_app()
    application.config.update(TESTING=True)
    
    yield application  

    close_connection()

@pytest.fixture
def client(app) -> FlaskClient:
    return app.test_client()

@pytest.fixture
def db_session(app):
    with app.app_context():
        session = get_session()
        yield session
        session.rollback()