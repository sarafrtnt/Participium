import pytest
 
pytestmark = pytest.mark.e2e
 
 
class TestSessionCleanup:
    def test_inactive_user_session_is_cleared(self, client, db):
        from tests.e2e.helpers import _make_user, login
 
        user = _make_user(db, username="will_be_disabled",
                          email="disabled@example.com", password="Pass1234!")
        db.commit()
        login(client, "disabled@example.com", "Pass1234!")
        assert client.get("/api/v1/users/me").status_code == 200
 
        user.is_active = False
        db.commit()
 
        assert client.get("/api/v1/users/me").status_code == 401
 
    def test_deleted_user_session_is_cleared(self, client, db):
        from tests.e2e.helpers import _make_user, login
 
        user = _make_user(db, username="will_be_deleted",
                          email="deleted@example.com", password="Pass1234!")
        db.commit()
        login(client, "deleted@example.com", "Pass1234!")
        assert client.get("/api/v1/users/me").status_code == 200
 
        db.delete(user)
        db.commit()
 
        assert client.get("/api/v1/users/me").status_code == 401