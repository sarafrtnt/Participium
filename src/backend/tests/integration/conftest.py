"""from __future__ import annotations
 
import os
 
import pytest
 
from participium.database import close_connection, create_all, get_session, open_connection
 
 

def pytest_configure(config):
    os.environ["DATABASE_URL"] = "sqlite+pysqlite:///:memory:"
 
 
@pytest.fixture
def db_session():
    open_connection()
    create_all()
    session = get_session()
 
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        close_connection()"""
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
def session(db_conn):          # ← era db_session, ora session
    s = get_session()
    yield s
    s.rollback()
 