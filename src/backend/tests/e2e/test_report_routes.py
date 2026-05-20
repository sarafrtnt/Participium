"""
E-03 — Report endpoints (pubblici e citizen)
"""
import io
import pytest
 
from participium.models.enums import ReportStatus, Role
from tests.e2e.helpers import _make_category, _make_user, _make_report, _add_photo, login
 
BASE = "/api/v1"
 
pytestmark = pytest.mark.e2e
 
 
def _fake_photo(filename="photo.jpg"):
    return (io.BytesIO(b"fake-image-data"), filename)
 
 
def _create_and_login_citizen(client, db, username, email, password="Pass1234!"):
    _make_user(db, username=username, email=email, password=password, role=Role.CITIZEN)
    db.commit()
    login(client, email, password)
 
 
def _create_and_login_operator(client, db, username, email, category_id, password="Pass1234!"):
    _make_user(db, username=username, email=email, password=password, role=Role.OPERATOR, category_id=category_id)
    db.commit()
    login(client, email, password)
 
 
class TestListReports:
    def test_list_returns_only_public(self, client, db):
        """E-03-a: solo i report con status pubblico compaiono nella lista."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c1", email="c1@e.com")
        db.commit()
        pub = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.ASSIGNED)
        _add_photo(db, pub.id)
        priv = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.PENDING_APPROVAL, title="Private")
        _add_photo(db, priv.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports")
        assert resp.status_code == 200
        ids = [r["id"] for r in resp.get_json()]
        assert pub.id in ids
        assert priv.id not in ids
 
    def test_list_filter_by_category(self, client, db):
        """E-03-b: filtro category_id restituisce solo i report di quella categoria."""
        cat1 = _make_category(db, name="Cat A")
        cat2 = _make_category(db, name="Cat B")
        citizen = _make_user(db, username="c2", email="c2@e.com")
        db.commit()
        r1 = _make_report(db, reporter_id=citizen.id, category_id=cat1.id, status=ReportStatus.ASSIGNED)
        _add_photo(db, r1.id)
        r2 = _make_report(db, reporter_id=citizen.id, category_id=cat2.id, status=ReportStatus.ASSIGNED, title="R2")
        _add_photo(db, r2.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports?category_id={cat1.id}")
        assert resp.status_code == 200
        ids = [r["id"] for r in resp.get_json()]
        assert r1.id in ids
        assert r2.id not in ids
 
    def test_list_filter_by_status(self, client, db):
        """E-03-c: filtro status=Assigned restituisce solo i report ASSIGNED."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c3", email="c3@e.com")
        db.commit()
        r1 = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.ASSIGNED)
        _add_photo(db, r1.id)
        r2 = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.RESOLVED, title="R2")
        _add_photo(db, r2.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports?status=Assigned")
        assert resp.status_code == 200
        statuses = [r["status"] for r in resp.get_json()]
        assert all(s == "Assigned" for s in statuses)
 
    def test_list_sort_asc(self, client, db):
        """E-03-d: sort=asc → il primo report ha id minore dell'ultimo."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c4", email="c4@e.com")
        db.commit()
        r1 = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.RESOLVED)
        _add_photo(db, r1.id)
        r2 = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.RESOLVED, title="R2")
        _add_photo(db, r2.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports?sort=asc")
        assert resp.status_code == 200
        items = resp.get_json()
        if len(items) >= 2:
            assert items[0]["id"] <= items[-1]["id"]
 
 
class TestReportDetail:
    def test_public_report_accessible_anonymously(self, client, db):
        """E-03-e: un report pubblico è visibile senza autenticazione."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c5", email="c5@e.com")
        db.commit()
        report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.ASSIGNED)
        _add_photo(db, report.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports/{report.id}")
        assert resp.status_code == 200
        assert resp.get_json()["id"] == report.id
 
    def test_non_public_report_blocked_for_anonymous(self, client, db):
        """E-03-f: un report non pubblico (PENDING) restituisce 403 senza login."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c6", email="c6@e.com")
        db.commit()
        report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.PENDING_APPROVAL)
        _add_photo(db, report.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports/{report.id}")
        assert resp.status_code == 403
 
    def test_reporter_can_see_own_pending_report(self, client, db):
        """E-03-f eccezione: il reporter vede il proprio report anche se non pubblico."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c7", email="c7@e.com", password="Pass1!")
        db.commit()
        report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.PENDING_APPROVAL)
        _add_photo(db, report.id)
        db.commit()
        login(client, "c7@e.com", "Pass1!")
 
        resp = client.get(f"{BASE}/reports/{report.id}")
        assert resp.status_code == 200
 
    def test_report_not_found(self, client):
        """E-03-g: id inesistente → 404."""
        resp = client.get(f"{BASE}/reports/99999")
        assert resp.status_code == 404
 
    def test_report_detail_structure(self, client, db):
        """E-03-e: il payload include can_access_messages e status_history."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c8", email="c8@e.com")
        db.commit()
        report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.RESOLVED)
        _add_photo(db, report.id)
        db.commit()
 
        data = client.get(f"{BASE}/reports/{report.id}").get_json()
        assert "can_access_messages" in data
        assert "status_history" in data
        assert isinstance(data["status_history"], list)
 
 
class TestExportReports:
    def test_export_returns_csv(self, client, db):
        """E-03-h: la risposta è text/csv con gli header attesi."""
        cat = _make_category(db)
        citizen = _make_user(db, username="c9", email="c9@e.com")
        db.commit()
        r = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.RESOLVED)
        _add_photo(db, r.id)
        db.commit()
 
        resp = client.get(f"{BASE}/reports/export")
        assert resp.status_code == 200
        assert "text/csv" in resp.content_type
        first_line = resp.data.decode("utf-8").splitlines()[0]
        for col in ["id", "title", "category", "status", "created_at", "latitude", "longitude"]:
            assert col in first_line
 
 
class TestCreateReport:
    def test_create_requires_login(self, client):
        """E-03-i: senza autenticazione → 401."""
        resp = client.post(f"{BASE}/reports", data={})
        assert resp.status_code == 401
 
    def test_create_with_photo_success(self, client, db):
        """E-03-j: payload completo con una foto → 201 e report nel body."""
        cat = _make_category(db)
        _create_and_login_citizen(client, db, "cph", "cph@e.com")
 
        resp = client.post(
            f"{BASE}/reports",
            data={
                "title": "Broken bench",
                "description": "The bench near the park is broken.",
                "category_id": str(cat.id),
                "latitude": "45.07",
                "longitude": "7.68",
                "is_anonymous": "false",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert resp.status_code == 201
        body = resp.get_json()
        assert body["title"] == "Broken bench"
        assert body["status"] == "Pending Approval"
 
    def test_create_without_photo_returns_400(self, client, db):
        """E-03-k: nessuna foto allegata → 400."""
        cat = _make_category(db)
        _create_and_login_citizen(client, db, "cnp", "cnp@e.com")
 
        resp = client.post(
            f"{BASE}/reports",
            data={
                "title": "No photo",
                "description": "Missing photo.",
                "category_id": str(cat.id),
                "latitude": "45.0",
                "longitude": "7.6",
            },
            content_type="multipart/form-data",
        )
        assert resp.status_code == 400
 
    def test_create_invalid_category_returns_400(self, client, db):
        """E-03-l: categoria inesistente → 400."""
        _create_and_login_citizen(client, db, "cic", "cic@e.com")
 
        resp = client.post(
            f"{BASE}/reports",
            data={
                "title": "Bad category",
                "description": "Category does not exist.",
                "category_id": "99999",
                "latitude": "45.0",
                "longitude": "7.6",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert resp.status_code == 400
 
    def test_operator_cannot_post_report(self, client, db):
        """E-03-i variante: un operator non è un citizen → 403."""
        cat = _make_category(db)
        _create_and_login_operator(client, db, "op_rep", "op_rep@e.com", cat.id)
 
        resp = client.post(
            f"{BASE}/reports",
            data={
                "title": "Op report",
                "description": "Operators cannot submit reports.",
                "category_id": str(cat.id),
                "latitude": "45.0",
                "longitude": "7.6",
                "photos": _fake_photo(),
            },
            content_type="multipart/form-data",
        )
        assert resp.status_code == 403
 
 
class TestFollowUnfollow:
    def _setup_public_report(self, db):
        cat = _make_category(db)
        citizen = _make_user(db, username="owner", email="owner@e.com")
        db.commit()
        db.expire_all()
        report = _make_report(db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.ASSIGNED)
        _add_photo(db, report.id)
        db.commit()
        db.expire_all()
        return report, cat
 
    def test_follow_success(self, client, db):
        """E-03-m: citizen loggato può seguire un report pubblico → followers_count aumenta."""
        report, _ = self._setup_public_report(db)
        _make_user(db, username="follower", email="follower@e.com", password="Pass1234!")
        db.commit()
        login(client, "follower@e.com", "Pass1234!")
 
        resp = client.post(f"{BASE}/reports/{report.id}/follow")
        assert resp.status_code == 200
        assert resp.get_json()["followers_count"] == 1
 
    def test_follow_requires_citizen_role(self, client, db):
        """E-03-n: un operator non può seguire un report → 403."""
        report, cat = self._setup_public_report(db)
        _make_user(db, username="opf", email="opf@e.com", password="Pass1234!", role=Role.OPERATOR, category_id=cat.id)
        db.commit()
        login(client, "opf@e.com", "Pass1234!")
 
        resp = client.post(f"{BASE}/reports/{report.id}/follow")
        assert resp.status_code == 403
 
    def test_follow_requires_login(self, client, db):
        """E-03-m: senza login → 401."""
        report, _ = self._setup_public_report(db)
        resp = client.post(f"{BASE}/reports/{report.id}/follow")
        assert resp.status_code == 401
 
    def test_unfollow_success(self, client, db):
        """E-03-o: citizen che sta seguendo un report può smettere → followers_count decresce."""
        report, _ = self._setup_public_report(db)
        _make_user(db, username="unfollower", email="unfollower@e.com", password="Pass1234!")
        db.commit()
        login(client, "unfollower@e.com", "Pass1234!")
 
        client.post(f"{BASE}/reports/{report.id}/follow")
        resp = client.delete(f"{BASE}/reports/{report.id}/follow")
        assert resp.status_code == 200
        assert resp.get_json()["followers_count"] == 0
 
    def test_follow_idempotent(self, client, db):
        """E-03-m robustezza: seguire due volte non duplica il contatore."""
        report, _ = self._setup_public_report(db)
        _make_user(db, username="idem", email="idem@e.com", password="Pass1234!")
        db.commit()
        login(client, "idem@e.com", "Pass1234!")
 
        client.post(f"{BASE}/reports/{report.id}/follow")
        resp = client.post(f"{BASE}/reports/{report.id}/follow")
        assert resp.status_code == 200
        assert resp.get_json()["followers_count"] == 1
 
 
class TestReportFilters:
    def test_invalid_status_filter_returns_400(self, client):
        """Copre api.py righe 42-43: status non valido → ValidationError → 400."""
        resp = client.get(f"{BASE}/reports?status=InvalidStatus")
        assert resp.status_code == 400
        assert "error" in resp.get_json()