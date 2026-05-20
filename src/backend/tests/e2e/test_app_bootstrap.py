"""
Test dedicati alla copertura di app.py riga 59:
session.pop("user_id") quando l'utente è stato disattivato o eliminato.
 
Le righe 35-40 (AUTO_INIT_DB / bootstrap) non possono essere testate
negli e2e senza rompere la connessione in-memory condivisa — vengono
coperte dai test unitari con mock.
"""
import pytest
 
pytestmark = pytest.mark.e2e
 
 
class TestSessionCleanup:
    def test_inactive_user_session_is_cleared(self, client, db):
        """
        app.py riga 59: utente con sessione attiva viene disattivato
        → before_request chiama session.pop("user_id") → 401.
        """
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
        """
        app.py riga 59 (variante): utente eliminato con sessione attiva
        → before_request pulisce la sessione → 401.
        """
        from tests.e2e.helpers import _make_user, login
 
        user = _make_user(db, username="will_be_deleted",
                          email="deleted@example.com", password="Pass1234!")
        db.commit()
        login(client, "deleted@example.com", "Pass1234!")
        assert client.get("/api/v1/users/me").status_code == 200
 
        db.delete(user)
        db.commit()
 
        assert client.get("/api/v1/users/me").status_code == 401