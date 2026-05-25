import pytest

from participium.models.enums import ReportStatus, Role
from tests.e2e.helpers import _add_photo, _make_category, _make_report, _make_user, login

BASE = "/api/v1"

pytestmark = pytest.mark.e2e


def _setup(db, suffix=""):
    cat = _make_category(db, name=f"Msg Cat{suffix}")
    operator = _make_user(
        db,
        username=f"op_msg{suffix}",
        email=f"op_msg{suffix}@e.com",
        password="Pass1234!",
        role=Role.OPERATOR,
        category_id=cat.id,
    )
    citizen = _make_user(
        db,
        username=f"cit_msg{suffix}",
        email=f"cit_msg{suffix}@e.com",
        password="Pass1234!",
    )
    db.commit()
    report = _make_report(
        db, reporter_id=citizen.id, category_id=cat.id, status=ReportStatus.ASSIGNED
    )
    _add_photo(db, report.id)
    db.commit()
    return cat, operator, citizen, report


class TestListMessages:

    def test_list_requires_login(self, client, db):
        _, _, _, report = _setup(db)
        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 401

    def test_list_blocked_for_non_reporter_citizen(self, client, db):
        _, _, _, report = _setup(db)
        _make_user(
            db, username="stranger", email="stranger@e.com", password="Pass1234!"
        )
        db.commit()
        login(client, "stranger@e.com", "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 403

    def test_list_accessible_to_reporter(self, client, db):
        _, _, citizen, report = _setup(db)
        login(client, citizen.email, "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 200
        assert isinstance(resp.get_json(), list)

    def test_list_accessible_to_operator_same_category(self, client, db):
        _, operator, _, report = _setup(db)
        login(client, operator.email, "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 200

    def test_list_accessible_to_admin(self, client, db):
        _, _, _, report = _setup(db)
        admin = _make_user(
            db,
            username="adm_msg",
            email="adm_msg@e.com",
            password="Pass1234!",
            role=Role.ADMIN,
        )
        db.commit()
        login(client, admin.email, "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 200

    def test_list_operator_wrong_category_blocked(self, client, db):
        _, _, _, report = _setup(db)
        other_cat = _make_category(db, name="Other Category")
        other_op = _make_user(
            db,
            username="other_op",
            email="other_op@e.com",
            password="Pass1234!",
            role=Role.OPERATOR,
            category_id=other_cat.id,
        )
        db.commit()
        login(client, other_op.email, "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 403

    def test_list_accessible_to_admin(self, client, db):
        _, _, _, report = _setup(db, "adm_lst")
        admin = _make_user(
            db,
            username="adm_msg2",
            email="adm_msg2@e.com",
            password="Pass1234!",
            role=Role.ADMIN,
        )
        db.commit()
        login(client, admin.email, "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 200

    def test_list_operator_wrong_category_blocked(self, client, db):
        _, _, _, report = _setup(db, "wrong_cat")
        other_cat = _make_category(db, name="Other Category Msg")
        other_op = _make_user(
            db,
            username="other_op_msg",
            email="other_op_msg@e.com",
            password="Pass1234!",
            role=Role.OPERATOR,
            category_id=other_cat.id,
        )
        db.commit()
        login(client, other_op.email, "Pass1234!")

        resp = client.get(f"{BASE}/reports/{report.id}/messages")
        assert resp.status_code == 403


class TestSendMessage:

    def test_operator_can_send_message(self, client, db):
        _, operator, _, report = _setup(db)
        login(client, operator.email, "Pass1234!")

        resp = client.post(
            f"{BASE}/reports/{report.id}/messages",
            json={"body": "We are looking into this issue."},
        )
        assert resp.status_code == 201
        body = resp.get_json()
        assert body["body"] == "We are looking into this issue."
        assert body["report_id"] == report.id

    def test_reporter_can_reply_after_operator(self, client, db):
        _, operator, citizen, report = _setup(db)
        login(client, operator.email, "Pass1234!")
        client.post(
            f"{BASE}/reports/{report.id}/messages",
            json={"body": "Initial operator message."},
        )
        client.post(f"{BASE}/auth/logout")

        login(client, citizen.email, "Pass1234!")
        resp = client.post(
            f"{BASE}/reports/{report.id}/messages", json={"body": "Thank you!"}
        )
        assert resp.status_code == 201

    def test_send_empty_body_returns_400(self, client, db):
        _, operator, _, report = _setup(db)
        login(client, operator.email, "Pass1234!")

        resp = client.post(
            f"{BASE}/reports/{report.id}/messages", json={"body": "   "}
        )
        assert resp.status_code == 400

    def test_send_missing_body_returns_400(self, client, db):
        _, operator, _, report = _setup(db)
        login(client, operator.email, "Pass1234!")

        resp = client.post(f"{BASE}/reports/{report.id}/messages", json={})
        assert resp.status_code == 400

    def test_send_without_access_returns_403(self, client, db):
        _, _, _, report = _setup(db)
        _make_user(
            db, username="intruder", email="intruder@e.com", password="Pass1234!"
        )
        db.commit()
        login(client, "intruder@e.com", "Pass1234!")

        resp = client.post(
            f"{BASE}/reports/{report.id}/messages",
            json={"body": "I should not be here."},
        )
        assert resp.status_code == 403

    def test_send_without_login_returns_401(self, client, db):
        _, _, _, report = _setup(db)
        resp = client.post(
            f"{BASE}/reports/{report.id}/messages", json={"body": "Anonymous."}
        )
        assert resp.status_code == 401

    def test_message_structure(self, client, db):
        _, operator, _, report = _setup(db)
        login(client, operator.email, "Pass1234!")

        resp = client.post(
            f"{BASE}/reports/{report.id}/messages",
            json={"body": "Structure check."},
        )
        assert resp.status_code == 201
        data = resp.get_json()
        for field in ["id", "report_id", "body", "sender", "recipient", "created_at"]:
            assert field in data, f"Campo mancante: {field}"

    def test_send_missing_body_returns_400(self, client, db):
        _, operator, _, report = _setup(db, "miss_body")
        login(client, operator.email, "Pass1234!")

        resp = client.post(f"{BASE}/reports/{report.id}/messages", json={})
        assert resp.status_code == 400

    def test_message_structure(self, client, db):
        _, operator, _, report = _setup(db, "struct_msg")
        login(client, operator.email, "Pass1234!")

        resp = client.post(
            f"{BASE}/reports/{report.id}/messages",
            json={"body": "Structure check."},
        )
        assert resp.status_code == 201
        data = resp.get_json()
        for field in ["id", "report_id", "body", "sender", "recipient", "created_at"]:
            assert field in data, f"Campo mancante: {field}"