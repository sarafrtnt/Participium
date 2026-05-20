
"""
E-06 — Operator endpoints
"""
import pytest
 
from participium.models.enums import ReportStatus, Role
from tests.e2e.helpers import _make_category, _make_user, _make_report, _add_photo, login
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
def _setup(db, suffix=""):
    """Crea categoria, operator, citizen e report PENDING con suffisso per unicità."""
    cat = _make_category(db, name=f"Op Cat{suffix}")
    operator = _make_user(db, username=f"op_{suffix}", email=f"op_{suffix}@e.com",
                          password="Pass1234!", role=Role.OPERATOR, category_id=cat.id)
    citizen = _make_user(db, username=f"cit_{suffix}", email=f"cit_{suffix}@e.com", password="Pass1234!")
    db.commit()
    report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.PENDING_APPROVAL)
    _add_photo(db, report.id)
    db.commit()
    return cat, operator, citizen, report
 
 
class TestPendingReports:
    def test_citizen_cannot_access_pending(self, client, db):
        """E-06-a: citizen → 403."""
        _, _, citizen, _ = _setup(db, "pend_a")
        login(client, citizen.email, "Pass1234!")
 
        resp = client.get(f"{BASE}/operator/reports/pending")
        assert resp.status_code == 403
 
    def test_operator_sees_pending_reports(self, client, db):
        """E-06-b: operator → 200, lista con i report PENDING."""
        _, operator, _, report = _setup(db, "pend_b")
        login(client, operator.email, "Pass1234!")
 
        resp = client.get(f"{BASE}/operator/reports/pending")
        assert resp.status_code == 200
        assert report.id in [r["id"] for r in resp.get_json()]
 
    def test_operator_does_not_see_assigned_in_pending(self, client, db):
        """E-06-b: i report già assegnati non compaiono nella lista pending."""
        cat, operator, citizen, _ = _setup(db, "pend_c")
        assigned = _make_report(db, reporter_id=citizen.id, category_id=cat.id,
                                status=ReportStatus.ASSIGNED, title="Assigned")
        _add_photo(db, assigned.id)
        db.commit()
        login(client, operator.email, "Pass1234!")
 
        ids = [r["id"] for r in client.get(f"{BASE}/operator/reports/pending").get_json()]
        assert assigned.id not in ids
 
    def test_admin_sees_pending_reports(self, client, db):
        """E-06-j: admin → 200, vede tutto."""
        _, _, _, report = _setup(db, "pend_d")
        admin = _make_user(db, username="adm_pend", email="adm_pend@e.com", password="Pass1234!", role=Role.ADMIN)
        db.commit()
        login(client, admin.email, "Pass1234!")
 
        resp = client.get(f"{BASE}/operator/reports/pending")
        assert resp.status_code == 200
        assert report.id in [r["id"] for r in resp.get_json()]
 
    def test_pending_requires_login(self, client):
        """E-06-a variante: senza login → 401."""
        resp = client.get(f"{BASE}/operator/reports/pending")
        assert resp.status_code == 401

    def test_operator_does_not_see_assigned_in_pending(self, client, db):
        """E-06-b: i report già assegnati non compaiono nella lista pending."""
        cat, operator, citizen, _ = _setup(db, "pend_c")
        assigned = _make_report(db, reporter_id=citizen.id, category_id=cat.id,
                            status=ReportStatus.ASSIGNED, title="Assigned")
        _add_photo(db, assigned.id)
        db.commit()
        login(client, operator.email, "Pass1234!")

        ids = [r["id"] for r in client.get(f"{BASE}/operator/reports/pending").get_json()]
        assert assigned.id not in ids    
 
 
class TestAssignedReports:
    def test_assigned_includes_unread_message_count(self, client, db):
        """E-06-c: il campo unread_message_count è presente in ogni voce."""
        cat, operator, citizen, _ = _setup(db, "asgd_a")
        assigned = _make_report(db, reporter_id=citizen.id, category_id=cat.id,
                                status=ReportStatus.ASSIGNED, title="Assigned")
        _add_photo(db, assigned.id)
        db.commit()
        login(client, operator.email, "Pass1234!")
 
        resp = client.get(f"{BASE}/operator/reports/assigned")
        assert resp.status_code == 200
        for item in resp.get_json():
            assert "unread_message_count" in item
 
    def test_assigned_requires_operator_role(self, client, db):
        """E-06-a assigned: citizen → 403."""
        _, _, citizen, _ = _setup(db, "asgd_b")
        login(client, citizen.email, "Pass1234!")
 
        resp = client.get(f"{BASE}/operator/reports/assigned")
        assert resp.status_code == 403
 
 
class TestAssignReport:
    def test_assign_success(self, client, db):
        """E-06-d: operator assegna un report PENDING → status=Assigned."""
        _, operator, _, report = _setup(db, "asgn_a")
        login(client, operator.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/assign")
        assert resp.status_code == 200
        assert resp.get_json()["status"] == "Assigned"
 
    def test_assign_wrong_category_returns_403(self, client, db):
        """E-06-e: operator di categoria diversa non può assegnare → 403."""
        _, _, _, report = _setup(db, "asgn_b")
        other_cat = _make_category(db, name="Other Cat asgn_b")
        other_op = _make_user(db, username="other_op_b", email="other_op_b@e.com",
                              password="Pass1234!", role=Role.OPERATOR, category_id=other_cat.id)
        db.commit()
        login(client, other_op.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/assign")
        assert resp.status_code == 403
 
    def test_assign_already_assigned_returns_400(self, client, db):
        """E-06-f: report già assegnato → 400."""
        cat, operator, citizen, _ = _setup(db, "asgn_c")
        already = _make_report(db, reporter_id=citizen.id, category_id=cat.id,
                               status=ReportStatus.ASSIGNED, title="Already assigned")
        _add_photo(db, already.id)
        db.commit()
        login(client, operator.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{already.id}/assign")
        assert resp.status_code == 400
 
    def test_assign_nonexistent_report_returns_404(self, client, db):
        """E-06-d variante: report inesistente → 404."""
        _, operator, _, _ = _setup(db, "asgn_d")
        login(client, operator.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/99999/assign")
        assert resp.status_code == 404
 
    def test_admin_can_assign_any_report(self, client, db):
        """E-06-j assign: admin assegna qualsiasi report → 200."""
        _, _, _, report = _setup(db, "asgn_e")
        admin = _make_user(db, username="adm_asgn", email="adm_asgn@e.com", password="Pass1234!", role=Role.ADMIN)
        db.commit()
        login(client, admin.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/assign")
        assert resp.status_code == 200
 
 
class TestUpdateStatus:
    def _assign(self, client, operator, report_id):
        """Assegna il report e mantiene la sessione dell'operator."""
        client.post(f"{BASE}/operator/reports/{report_id}/assign")
 
    def test_update_status_in_progress(self, client, db):
        """E-06-g: Assigned → In Progress → 200."""
        _, operator, _, report = _setup(db, "stat_a")
        login(client, operator.email, "Pass1234!")
        self._assign(client, operator, report.id)
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status", json={"status": "In Progress"})
        assert resp.status_code == 200
        assert resp.get_json()["status"] == "In Progress"
 
    def test_update_status_resolved(self, client, db):
        """E-06-g: Assigned → Resolved → 200."""
        _, operator, _, report = _setup(db, "stat_b")
        login(client, operator.email, "Pass1234!")
        self._assign(client, operator, report.id)
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status", json={"status": "Resolved"})
        assert resp.status_code == 200
        assert resp.get_json()["status"] == "Resolved"
 
    def test_reject_without_note_returns_400(self, client, db):
        """E-06-h: status REJECTED senza note → 400."""
        _, operator, _, report = _setup(db, "stat_c")
        login(client, operator.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status", json={"status": "Rejected"})
        assert resp.status_code == 400
 
    def test_reject_with_note_succeeds(self, client, db):
        """E-06-h variante: REJECTED con note → 200."""
        _, operator, _, report = _setup(db, "stat_d")
        login(client, operator.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status",
                           json={"status": "Rejected", "note": "Out of scope."})
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["status"] == "Rejected"
        assert data["rejection_reason"] == "Out of scope."
 
    def test_invalid_transition_returns_400(self, client, db):
        """E-06-i: transizione non consentita (Pending → Resolved) → 400."""
        _, operator, _, report = _setup(db, "stat_e")
        login(client, operator.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status", json={"status": "Resolved"})
        assert resp.status_code == 400
 
    def test_invalid_status_value_returns_400(self, client, db):
        """E-06-i variante: valore status non valido → 400."""
        _, operator, _, report = _setup(db, "stat_f")
        login(client, operator.email, "Pass1234!")
        self._assign(client, operator, report.id)
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status", json={"status": "Nonexistent"})
        assert resp.status_code == 400
 
    def test_update_status_requires_operator_role(self, client, db):
        """E-06-a status: citizen → 403."""
        _, _, citizen, report = _setup(db, "stat_g")
        login(client, citizen.email, "Pass1234!")
 
        resp = client.post(f"{BASE}/operator/reports/{report.id}/status", json={"status": "Assigned"})
        assert resp.status_code == 403
 
    def test_status_history_updated(self, client, db):
        """E-06-g: la risposta dell'update contiene la nuova voce in status_history."""
        _, operator, _, report = _setup(db, "stat_h")
        login(client, operator.email, "Pass1234!")
        self._assign(client, operator, report.id)
 
        resp = client.post(
            f"{BASE}/operator/reports/{report.id}/status",
            json={"status": "In Progress"},
        )
        assert resp.status_code == 200
        data = resp.get_json()
        statuses = [h["new_status"] for h in data["status_history"]]
        assert "In Progress" in statuses

    def test_reject_with_note_succeeds(self, client, db):
        """E-06-h variante: REJECTED con note → 200 e rejection_reason nel body."""
        _, operator, _, report = _setup(db, "stat_rej")
        login(client, operator.email, "Pass1234!")

        resp = client.post(f"{BASE}/operator/reports/{report.id}/status",
                        json={"status": "Rejected", "note": "Out of scope."})
        assert resp.status_code == 200
        data = resp.get_json()
        assert data["status"] == "Rejected"
        assert data["rejection_reason"] == "Out of scope."

    def test_status_history_updated(self, client, db):
        """E-06-g: la risposta dell'update contiene la nuova voce in status_history."""
        _, operator, _, report = _setup(db, "stat_hist")
        login(client, operator.email, "Pass1234!")
        client.post(f"{BASE}/operator/reports/{report.id}/assign")

        resp = client.post(f"{BASE}/operator/reports/{report.id}/status",
                            json={"status": "In Progress"})
        assert resp.status_code == 200
        statuses = [h["new_status"] for h in resp.get_json()["status_history"]]
        assert "In Progress" in statuses    