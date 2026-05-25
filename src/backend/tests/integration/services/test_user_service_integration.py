# tests/integration/test_user_service_integration.py
"""
Test di integrazione per UserService.
 
Le fixture locali active_category, plain_user, operator_user
vengono sostituite con chiamate a helpers.py.
La logica dei test rimane identica.
"""
from __future__ import annotations
 
from unittest.mock import MagicMock
 
import pytest
 
from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.enums import ReportStatus, Role
from participium.models.message import Message
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.models.user import User
from participium.repositories.category_repository import CategoryRepository
from participium.repositories.notification_repository import NotificationRepository
from participium.repositories.token_repository import TokenRepository
from participium.repositories.user_repository import UserRepository
from participium.services.storage_service import StorageService
from participium.services.user_service import UserService
from tests.integration.helpers import seed_category, seed_user
 
pytestmark = pytest.mark.integration
 
 
# ══════════════════════════════════════════════════════════════════════════════
# Fixture
# ══════════════════════════════════════════════════════════════════════════════
 
@pytest.fixture
def active_category(session):
    cat = seed_category(session, name="Test Category", is_active=True)
    session.commit()
    return cat
 
 
@pytest.fixture
def inactive_category(session):
    cat = seed_category(session, name="Inactive Category", is_active=False)
    session.commit()
    return cat
 
 
@pytest.fixture
def plain_user(session):
    user = seed_user(
        session, username="citizen_one", email="mario@example.com",
        password="password123", role=Role.CITIZEN,
    )
    session.commit()
    return user
 
 
@pytest.fixture
def operator_user(session, active_category):
    user = seed_user(
        session, username="operator_one", email="luigi@example.com",
        password="password123", role=Role.OPERATOR,
        category_id=active_category.id,
    )
    session.commit()
    return user
 
 
@pytest.fixture
def user_service(session):
    return UserService(
        session=session,
        user_repository=UserRepository(session),
        category_repository=CategoryRepository(session),
        token_repository=TokenRepository(session),
        notification_repository=NotificationRepository(session),
        storage_service=StorageService(),
    )
 
 
# ══════════════════════════════════════════════════════════════════════════════
# create_user
# ══════════════════════════════════════════════════════════════════════════════
 
class TestCreateUser:
 
    def test_creates_citizen_successfully(self, user_service, session):
        payload = {
            "username": "newuser", "first_name": "Anna", "last_name": "Bianchi",
            "email": "anna@example.com", "password": "secret", "role": Role.CITIZEN.value,
        }
        user = user_service.create_user(payload)
 
        assert user.id is not None
        assert user.username == "newuser"
        assert user.role == Role.CITIZEN
        assert user.is_email_verified is True
 
    def test_email_stored_lowercase(self, user_service):
        payload = {
            "username": "caseuser", "first_name": "A", "last_name": "B",
            "email": "Anna.Bianchi@Example.COM", "password": "secret",
            "role": Role.CITIZEN.value,
        }
        user = user_service.create_user(payload)
        assert user.email == "anna.bianchi@example.com"
 
    def test_creates_operator_with_valid_category(self, user_service, active_category):
        payload = {
            "username": "op1", "first_name": "Luigi", "last_name": "Verdi",
            "email": "op@example.com", "password": "secret",
            "role": Role.OPERATOR.value, "category_id": active_category.id,
        }
        user = user_service.create_user(payload)
        assert user.category_id == active_category.id
 
    def test_raises_if_username_duplicate(self, user_service, plain_user):
        payload = {
            "username": plain_user.username, "first_name": "X", "last_name": "Y",
            "email": "unique@example.com", "password": "secret",
            "role": Role.CITIZEN.value,
        }
        with pytest.raises(ValidationError, match="Username already in use"):
            user_service.create_user(payload)
 
    def test_raises_if_email_duplicate(self, user_service, plain_user):
        payload = {
            "username": "uniqueuser", "first_name": "X", "last_name": "Y",
            "email": plain_user.email, "password": "secret",
            "role": Role.CITIZEN.value,
        }
        with pytest.raises(ValidationError, match="Email already in use"):
            user_service.create_user(payload)
 
    def test_raises_for_invalid_role(self, user_service):
        payload = {
            "username": "badrole", "first_name": "X", "last_name": "Y",
            "email": "badrole@example.com", "password": "secret", "role": "SUPERADMIN",
        }
        with pytest.raises(ValidationError, match="Invalid user role"):
            user_service.create_user(payload)
 
    def test_operator_without_category_raises(self, user_service):
        payload = {
            "username": "op_nocat", "first_name": "X", "last_name": "Y",
            "email": "opnocat@example.com", "password": "secret",
            "role": Role.OPERATOR.value,
        }
        with pytest.raises(ValidationError, match="category"):
            user_service.create_user(payload)
 
    def test_operator_with_inactive_category_raises(self, user_service, inactive_category):
        payload = {
            "username": "op_inact", "first_name": "X", "last_name": "Y",
            "email": "opinact@example.com", "password": "secret",
            "role": Role.OPERATOR.value, "category_id": inactive_category.id,
        }
        with pytest.raises(ValidationError, match="valid active category"):
            user_service.create_user(payload)
 
 
# ══════════════════════════════════════════════════════════════════════════════
# get_user / list_users
# ══════════════════════════════════════════════════════════════════════════════
 
class TestGetUser:
 
    def test_returns_existing_user(self, user_service, plain_user):
        fetched = user_service.get_user(plain_user.id)
        assert fetched.id == plain_user.id
 
    def test_raises_not_found_for_unknown_id(self, user_service):
        with pytest.raises(NotFoundError, match="User not found"):
            user_service.get_user(99999)
 
 
class TestListUsers:
 
    def test_returns_all_users(self, user_service, plain_user, session):
        second = seed_user(session, username="second", email="second@example.com")
        session.commit()
        users = user_service.list_users()
        assert len(users) == 2
 
 
# ══════════════════════════════════════════════════════════════════════════════
# update_profile
# ══════════════════════════════════════════════════════════════════════════════
 
class TestUpdateProfile:
 
    def test_updates_username(self, user_service, plain_user):
        updated = user_service.update_profile(plain_user, username="new_username")
        assert updated.username == "new_username"
 
    def test_raises_if_username_taken(self, user_service, plain_user, session):
        other = seed_user(session, username="already_taken", email="at@example.com")
        session.commit()
        with pytest.raises(ValidationError, match="Username already in use"):
            user_service.update_profile(plain_user, username="already_taken")
 
    def test_profile_picture_saved(self, user_service, plain_user):
        mock_file = MagicMock()
        mock_file.filename = "avatar.png"
        updated = user_service.update_profile(plain_user, profile_picture=mock_file)
        assert updated.profile_picture_path == "simulated-file"
 
 
# ══════════════════════════════════════════════════════════════════════════════
# update_user
# ══════════════════════════════════════════════════════════════════════════════
 
class TestUpdateUser:
 
    def test_updates_basic_fields(self, user_service, plain_user):
        updated = user_service.update_user(plain_user.id, {"first_name": "Giuseppe"})
        assert updated.first_name == "Giuseppe"
 
    def test_promotes_citizen_to_operator(self, user_service, plain_user, active_category):
        updated = user_service.update_user(
            plain_user.id,
            {"role": Role.OPERATOR.value, "category_id": active_category.id},
        )
        assert updated.role == Role.OPERATOR
        assert updated.category_id == active_category.id
 
    def test_demotes_operator_clears_category(self, user_service, operator_user):
        updated = user_service.update_user(operator_user.id, {"role": Role.CITIZEN.value})
        assert updated.category_id is None
 
    def test_raises_for_unknown_user_id(self, user_service):
        with pytest.raises(NotFoundError):
            user_service.update_user(99999, {"first_name": "X"})
 
 
# ══════════════════════════════════════════════════════════════════════════════
# delete_account
# ══════════════════════════════════════════════════════════════════════════════
 
class TestDeleteAccount:
 
    def test_deletes_user(self, user_service, plain_user, session):
        user_id = plain_user.id
        user_service.delete_account(plain_user)
        assert UserRepository(session).get_by_id(user_id) is None
 
    def test_anonymises_reports(self, user_service, plain_user, session, active_category):
        from sqlalchemy import select
 
        report = Report(
            reporter_id=plain_user.id, is_anonymous=False,
            title="Test", description="Desc",
            latitude=45.0, longitude=7.0,
            category_id=active_category.id,
            status=ReportStatus.PENDING_APPROVAL,
        )
        session.add(report)
        session.commit()
 
        user_service.delete_account(plain_user)
        session.expire_all()
 
        refreshed = session.scalars(
            select(Report).where(Report.id == report.id)
        ).first()
        assert refreshed.reporter_id is None
        assert refreshed.is_anonymous is True
 
    def test_nullifies_message_sender(self, user_service, plain_user, session, active_category):
        from sqlalchemy import select
 
        other = seed_user(session, username="receiver", email="receiver@example.com")
        session.flush()
        msg = Message(
            sender_id=plain_user.id, recipient_id=other.id,
            body="ciao", report_id=1,
        )
        session.add(msg)
        session.commit()
 
        user_service.delete_account(plain_user)
        session.expire_all()
 
        refreshed = session.scalars(
            select(Message).where(Message.id == msg.id)
        ).first()
        assert refreshed.sender_id is None
        assert refreshed.recipient_id == other.id
 