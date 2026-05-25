import pytest
import sqlalchemy

from participium.database import get_session, remove_session

_TABLES = [
    "report_followers",
    "messages",
    "report_status_history",
    "report_photos",
    "notifications",
    "email_verification_tokens",
    "reports",
    "users",
    "categories",
]


@pytest.fixture(autouse=True)
def clean_db(app):
    with app.app_context():
        s = get_session()
        s.execute(sqlalchemy.text("PRAGMA foreign_keys = OFF"))
        for table in _TABLES:
            s.execute(sqlalchemy.text(f"DELETE FROM {table}"))
        s.execute(sqlalchemy.text("PRAGMA foreign_keys = ON"))
        s.commit()
        remove_session()
    yield


@pytest.fixture()
def db(app):
    with app.app_context():
        s = get_session()
        yield s
        s.commit()
        remove_session()