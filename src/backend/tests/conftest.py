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
    try:
        from participium.database.session import SessionLocal
    except ImportError:
        from participium.database import SessionLocal
    SessionLocal.configure(expire_on_commit=True)


@pytest.fixture(scope="session")
def app():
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
    with app.app_context():
        s = get_session()
        yield s
        s.rollback()