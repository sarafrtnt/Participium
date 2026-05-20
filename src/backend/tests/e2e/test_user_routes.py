
"""
E-05 — User profile endpoints
"""
import pytest
 
from participium.models.enums import Role
from tests.e2e.helpers import (
    _make_category, _make_user, _make_report, _add_photo,
    _add_notification, login,
)
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
def _create_and_login(client, db, username, email, password="Pass1234!"):
    user = _make_user(db, username=username, email=email, password=password)
    db.commit()
    login(client, email, password)
    return user
 
 
class TestGetMe:
    def test_me_requires_login(self, client):
        """E-05-a: senza login → 401."""
        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 401
 
    def test_me_returns_user_data(self, client, db):
        """E-05-b: dati corretti dell'utente autenticato."""
        _create_and_login(client, db, "mereader", "mereader@e.com")
 
        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["username"] == "mereader"
        assert data["email"] == "mereader@e.com"
        assert data["role"] == "citizen"
 
    def test_me_includes_all_required_fields(self, client, db):
        """E-05-b: tutti i campi obbligatori sono presenti nel body."""
        _create_and_login(client, db, "mefields", "mefields@e.com")
 
        data = client.get(f"{BASE}/users/me").get_json()
        for field in ["id", "username", "first_name", "last_name", "email",
                      "role", "is_active", "is_email_verified", "email_notifications_enabled"]:
            assert field in data, f"Campo mancante: {field}"
 
 
class TestUpdateMe:
    def test_update_username(self, client, db):
        """E-05-c: aggiornamento username → 200, valore aggiornato nel body."""
        _create_and_login(client, db, "oldname", "oldname@e.com")
 
        resp = client.put(f"{BASE}/users/me", json={"username": "newname"})
        assert resp.status_code == 200
        assert resp.get_json()["username"] == "newname"
 
    def test_update_first_and_last_name(self, client, db):
        """E-05-c: aggiornamento first_name e last_name."""
        _create_and_login(client, db, "nameuser", "nameuser@e.com")
 
        resp = client.put(f"{BASE}/users/me", json={"first_name": "Mario", "last_name": "Rossi"})
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["first_name"] == "Mario"
        assert data["last_name"] == "Rossi"
 
    def test_update_duplicate_username_returns_400(self, client, db):
        """E-05-d: username già usato da un altro account → 400."""
        _make_user(db, username="taken_name", email="taken_name@e.com")
        _create_and_login(client, db, "myuser", "myuser@e.com")
 
        resp = client.put(f"{BASE}/users/me", json={"username": "taken_name"})
        assert resp.status_code == 400
 
    def test_update_requires_login(self, client):
        """E-05-a PUT: senza login → 401."""
        resp = client.put(f"{BASE}/users/me", json={"username": "x"})
        assert resp.status_code == 401
 
    def test_update_email_notifications(self, client, db):
        """E-05-c: modifica email_notifications_enabled."""
        _create_and_login(client, db, "notifpref", "notifpref@e.com")
 
        resp = client.put(f"{BASE}/users/me", json={"email_notifications_enabled": False})
        assert resp.status_code == 200
        assert resp.get_json()["email_notifications_enabled"] is False
    
    def test_update_via_json_without_notification_field(self, client, db):
        """
        Copre il branch elif in update_me_api:
        payload JSON che non contiene email_notifications_enabled →
        il branch elif non viene preso, il campo non viene toccato.
        """
        _create_and_login(client, db, "noelifbranch", "noelifbranch@e.com")

        resp = client.put(f"{BASE}/users/me", json={"last_name": "Aggiornato"})
        assert resp.status_code == 200
        assert resp.get_json()["last_name"] == "Aggiornato"
        # email_notifications_enabled non è nel payload → rimane invariato (True di default)
        assert resp.get_json()["email_notifications_enabled"] is True

    def test_update_via_multipart_form(self, client, db):
        """
        Copre il branch if request.form in update_me_api:
        quando il payload arriva come multipart/form-data (invece di JSON),
        email_notifications_enabled viene letto dalla presenza del campo nel form.
        Campo presente nel form → True. Campo assente → False.
        """
        _create_and_login(client, db, "formupdate", "formupdate@e.com")

        # Campo presente nel form → email_notifications_enabled = True
        resp = client.put(
            f"{BASE}/users/me",
            data={"last_name": "FormAggiornato", "email_notifications_enabled": "on"},
            content_type="multipart/form-data",
        )
        assert resp.status_code == 200
        assert resp.get_json()["last_name"] == "FormAggiornato"
        assert resp.get_json()["email_notifications_enabled"] is True

    def test_update_via_multipart_form_without_notification_field(self, client, db):
        """
        Secondo caso del branch if request.form:
        campo email_notifications_enabled ASSENTE dal form → diventa False
        (la logica in api.py è: "email_notifications_enabled" in request.form).
        """
        _create_and_login(client, db, "formupdate2", "formupdate2@e.com")

        resp = client.put(
            f"{BASE}/users/me",
            data={"last_name": "FormSenzaNotif"},
            content_type="multipart/form-data",
        )
        assert resp.status_code == 200
        assert resp.get_json()["last_name"] == "FormSenzaNotif"
        # Campo assente dal form → False
        assert resp.get_json()["email_notifications_enabled"] is False

 
class TestDeleteMe:
    def test_delete_account_success(self, client, db):
        """E-05-e: eliminazione account → 200."""
        _create_and_login(client, db, "todelete", "todelete@e.com")
 
        resp = client.delete(f"{BASE}/users/me")
        assert resp.status_code == 200
        assert "deleted" in resp.get_json()["message"].lower()
 
    def test_delete_clears_session(self, client, db):
        """E-05-e: dopo delete /users/me → 401."""
        _create_and_login(client, db, "deleteme2", "deleteme2@e.com")
 
        client.delete(f"{BASE}/users/me")
        resp = client.get(f"{BASE}/users/me")
        assert resp.status_code == 401
 
    def test_delete_requires_login(self, client):
        """E-05-a DELETE: senza login → 401."""
        resp = client.delete(f"{BASE}/users/me")
        assert resp.status_code == 401
 
 
class TestMyReports:
    def test_my_reports_returns_list(self, client, db):
        """E-05-f: restituisce la lista dei report del citizen autenticato."""
        cat = _make_category(db)
        user = _create_and_login(client, db, "reporter_me", "reporter_me@e.com")
        report = _make_report(db, reporter_id=user.id, category_id=cat.id)
        _add_photo(db, report.id)
        db.commit()
 
        resp = client.get(f"{BASE}/users/me/reports")
        assert resp.status_code == 200
        ids = [r["id"] for r in resp.get_json()]
        assert report.id in ids
 
    def test_my_reports_excludes_others(self, client, db):
        """E-05-f: i report di altri utenti non compaiono."""
        cat = _make_category(db)
        other = _make_user(db, username="other_rep", email="other_rep@e.com")
        db.commit()
        other_report = _make_report(db, reporter_id=other.id, category_id=cat.id, title="Other")
        _add_photo(db, other_report.id)
        _create_and_login(client, db, "me_rep", "me_rep@e.com")
 
        resp = client.get(f"{BASE}/users/me/reports")
        assert resp.status_code == 200
        ids = [r["id"] for r in resp.get_json()]
        assert other_report.id not in ids
 
    def test_my_reports_requires_login(self, client):
        """E-05-a variante: senza login → 401."""
        resp = client.get(f"{BASE}/users/me/reports")
        assert resp.status_code == 401
 
 
class TestMyNotifications:
    def test_list_notifications(self, client, db):
        """E-05-g: restituisce la lista delle notifiche dell'utente."""
        user = _create_and_login(client, db, "notifuser", "notifuser@e.com")
        _add_notification(db, user.id)
        db.commit()
 
        resp = client.get(f"{BASE}/users/me/notifications")
        assert resp.status_code == 200
        assert len(resp.get_json()) >= 1
 
    def test_list_notifications_structure(self, client, db):
        """E-05-g: ogni notifica ha i campi obbligatori."""
        user = _create_and_login(client, db, "notifstruct", "notifstruct@e.com")
        _add_notification(db, user.id)
        db.commit()
 
        items = client.get(f"{BASE}/users/me/notifications").get_json()
        for field in ["id", "type", "title", "body", "is_read", "created_at"]:
            assert field in items[0], f"Campo mancante: {field}"
 
    def test_list_notifications_requires_login(self, client):
        """E-05-a notifiche: senza login → 401."""
        resp = client.get(f"{BASE}/users/me/notifications")
        assert resp.status_code == 401
 
    def test_empty_notifications_list(self, client, db):
        """E-05-g: nessuna notifica → lista vuota."""
        _create_and_login(client, db, "nonotif", "nonotif@e.com")
 
        resp = client.get(f"{BASE}/users/me/notifications")
        assert resp.status_code == 200
        assert resp.get_json() == []
 
 
class TestMarkNotificationRead:
    def test_mark_as_read_success(self, client, db):
        """E-05-h: marcare una propria notifica come letta → is_read=True."""
        user = _create_and_login(client, db, "readnotif", "readnotif@e.com")
        notif = _add_notification(db, user.id)
        db.commit()
 
        resp = client.post(f"{BASE}/users/me/notifications/{notif.id}/read")
        assert resp.status_code == 200
        assert resp.get_json()["is_read"] is True
 
    def test_mark_other_user_notification_returns_403(self, client, db):
        """E-05-i: tentare di leggere la notifica di un altro utente → 403."""
        other = _make_user(db, username="other_notif", email="other_notif@e.com")
        db.commit()
        other_notif = _add_notification(db, other.id)
        db.commit()
        _create_and_login(client, db, "intruder_notif", "intruder_notif@e.com")
 
        resp = client.post(f"{BASE}/users/me/notifications/{other_notif.id}/read")
        assert resp.status_code == 403
 
    def test_mark_nonexistent_notification_returns_404(self, client, db):
        """E-05-h variante: notifica inesistente → 404."""
        _create_and_login(client, db, "nonotif404", "nonotif404@e.com")
 
        resp = client.post(f"{BASE}/users/me/notifications/99999/read")
        assert resp.status_code == 404
 
    def test_mark_read_requires_login(self, client):
        """E-05-a notifica read: senza login → 401."""
        resp = client.post(f"{BASE}/users/me/notifications/1/read")
        assert resp.status_code == 401
 