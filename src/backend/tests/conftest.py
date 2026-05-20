import os
import pytest
 
os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["AUTO_INIT_DB"] = "false"
os.environ["BOOTSTRAP_REFERENCE_DATA"] = "false"
os.environ["BOOTSTRAP_DEMO_DATA"] = "false"
os.environ["MAIL_BACKEND"] = "console"
os.environ["EXPOSE_VERIFICATION_LINKS"] = "true"
os.environ["FRONTEND_ORIGIN"] = "http://localhost:5173"
 
from participium.app import create_app
from participium.config.settings import Settings
from participium.database import create_all, get_session
 
 
def _reconfigure_session_for_tests():
    """
    Riconfigura la scoped_session con expire_on_commit=True.
    Con expire_on_commit=False (default dell'app), SQLAlchemy restituisce
    oggetti dalla cache identity map dopo un commit, rendendo i test
    non deterministici. Con True, ogni accesso a un attributo dopo commit
    rilegge dal DB.
    """
    try:
        # Struttura a package: participium/database/session.py
        from participium.database.session import SessionLocal
    except ImportError:
        # Fallback: struttura flat
        from participium.database import SessionLocal
    SessionLocal.configure(expire_on_commit=True)
 
 
@pytest.fixture(scope="session")
def app():
    """App Flask con SQLite in-memory, seed disabilitato."""
    settings = Settings.from_env()
    application = create_app(settings)
    application.config["TESTING"] = True
 
    with application.app_context():
        create_all()
 
    _reconfigure_session_for_tests()
 
    return application
 
 
@pytest.fixture()
def client(app):
    return app.test_client()
 
 
@pytest.fixture()
def db_session(app):
    """Sessione pulita per ogni test integration/e2e."""
    with app.app_context():
        s = get_session()
        yield s
        s.rollback()