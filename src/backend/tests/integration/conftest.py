import pytest
from participium.database import close_connection, create_all, get_session, open_connection


@pytest.fixture()
def db_conn(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")
    conn = open_connection()
    create_all()
    yield conn
    close_connection()


@pytest.fixture()
def session(db_conn):         
    s = get_session()
    yield s
    s.rollback()
 