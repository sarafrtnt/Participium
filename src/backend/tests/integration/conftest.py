import pytest
from participium.database import close_connection, create_all, get_session, open_connection

@pytest.fixture(scope="session", autouse=True)
def setup_test_database(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite+pysqlite:///:memory:")

@pytest.fixture
def db_session():
    open_connection()
    create_all()
    session = get_session()
    
    yield session 
    
    session.rollback() 
    close_connection()