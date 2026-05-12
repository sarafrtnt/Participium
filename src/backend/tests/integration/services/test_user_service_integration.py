from __future__ import annotations
 
import pytest
from unittest.mock import MagicMock  # usato solo per simulare FileStorage
from participium.core.exceptions import NotFoundError, ValidationError
from participium.services.storage_service import StorageService
from participium.core.security import hash_password
from participium.models.enums import Role
from participium.models.message import Message
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.models.user import User
from participium.services.user_service import UserService
from participium.models.enums import ReportStatus
 
 
pytestmark = pytest.mark.integration
 
 

@pytest.fixture
def active_category(db_session):
    from participium.models.category import Category
    category = Category(name="Test Category", is_active=True)
    db_session.add(category)
    db_session.commit()
    return category
 
 
@pytest.fixture
def inactive_category(db_session):
    from participium.models.category import Category
    category = Category(name="Inactive Category", is_active=False)
    db_session.add(category)
    db_session.commit()
    return category
 
 
@pytest.fixture
def plain_user(db_session):
    user = User(
        username="citizen_one",
        first_name="Mario",
        last_name="Rossi",
        email="mario@example.com",
        password_hash=hash_password("password123"),
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )
    db_session.add(user)
    db_session.commit()
    return user
 
 
@pytest.fixture
def operator_user(db_session, active_category):
    user = User(
        username="operator_one",
        first_name="Luigi",
        last_name="Verdi",
        email="luigi@example.com",
        password_hash=hash_password("password123"),
        role=Role.OPERATOR,
        category_id=active_category.id,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )
    db_session.add(user)
    db_session.commit()
    return user
 
 
@pytest.fixture
def user_service(db_session):
    from participium.repositories.category_repository import CategoryRepository
    from participium.repositories.notification_repository import NotificationRepository
    from participium.repositories.token_repository import TokenRepository
    from participium.repositories.user_repository import UserRepository
 
    return UserService(
        session=db_session,
        user_repository=UserRepository(db_session),
        category_repository=CategoryRepository(db_session),
        token_repository=TokenRepository(db_session),
        notification_repository=NotificationRepository(db_session),
        storage_service=StorageService(),
    )
 
 
class TestCreateUser:
 
    def test_creates_citizen_successfully(self, user_service, db_session):
        payload = {
            "username": "newuser",
            "first_name": "Anna",
            "last_name": "Bianchi",
            "email": "anna@example.com",
            "password": "secret",
            "role": Role.CITIZEN.value,
        }
        user = user_service.create_user(payload)
 
        assert user.id is not None
        assert user.username == "newuser"
        assert user.email == "anna@example.com"
        assert user.role == Role.CITIZEN
        assert user.is_email_verified is True
 
    def test_email_stored_lowercase(self, user_service):
        payload = {
            "username": "caseuser",
            "first_name": "A",
            "last_name": "B",
            "email": "Anna.Bianchi@Example.COM",
            "password": "secret",
            "role": Role.CITIZEN.value,
        }
        user = user_service.create_user(payload)
        assert user.email == "anna.bianchi@example.com"
 
    def test_username_stripped(self, user_service):
        payload = {
            "username": "  spaceduser  ",
            "first_name": "A",
            "last_name": "B",
            "email": "spaced@example.com",
            "password": "secret",
            "role": Role.CITIZEN.value,
        }
        user = user_service.create_user(payload)
        assert user.username == "spaceduser"
 
    def test_creates_operator_with_valid_category(self, user_service, active_category):
        payload = {
            "username": "op1",
            "first_name": "Luigi",
            "last_name": "Verdi",
            "email": "op@example.com",
            "password": "secret",
            "role": Role.OPERATOR.value,
            "category_id": active_category.id,
        }
        user = user_service.create_user(payload)
        assert user.category_id == active_category.id
 
    def test_raises_if_required_field_missing(self, user_service):
        payload = {
            "username": "incomplete",
            "first_name": "X",
            # 'last_name' mancante
            "email": "x@example.com",
            "password": "secret",
            "role": Role.CITIZEN.value,
        }
        with pytest.raises(ValidationError, match="last_name"):
            user_service.create_user(payload)
 
    def test_raises_if_username_duplicate(self, user_service, plain_user):
        payload = {
            "username": plain_user.username,
            "first_name": "X",
            "last_name": "Y",
            "email": "unique@example.com",
            "password": "secret",
            "role": Role.CITIZEN.value,
        }
        with pytest.raises(ValidationError, match="Username already in use"):
            user_service.create_user(payload)
 
    def test_raises_if_email_duplicate(self, user_service, plain_user):
        payload = {
            "username": "uniqueuser",
            "first_name": "X",
            "last_name": "Y",
            "email": plain_user.email,
            "password": "secret",
            "role": Role.CITIZEN.value,
        }
        with pytest.raises(ValidationError, match="Email already in use"):
            user_service.create_user(payload)
 
    def test_raises_for_invalid_role(self, user_service):
        payload = {
            "username": "badrole",
            "first_name": "X",
            "last_name": "Y",
            "email": "badrole@example.com",
            "password": "secret",
            "role": "SUPERADMIN",
        }
        with pytest.raises(ValidationError, match="Invalid user role"):
            user_service.create_user(payload)
 
    def test_operator_without_category_raises(self, user_service):
        payload = {
            "username": "op_nocat",
            "first_name": "X",
            "last_name": "Y",
            "email": "opnocat@example.com",
            "password": "secret",
            "role": Role.OPERATOR.value,
            # category_id assente
        }
        with pytest.raises(ValidationError, match="category"):
            user_service.create_user(payload)
 
    def test_operator_with_inactive_category_raises(self, user_service, inactive_category):
        payload = {
            "username": "op_inact",
            "first_name": "X",
            "last_name": "Y",
            "email": "opinact@example.com",
            "password": "secret",
            "role": Role.OPERATOR.value,
            "category_id": inactive_category.id,
        }
        with pytest.raises(ValidationError, match="valid active category"):
            user_service.create_user(payload)
 
    def test_operator_with_nonexistent_category_raises(self, user_service):
        payload = {
            "username": "op_nocatid",
            "first_name": "X",
            "last_name": "Y",
            "email": "opnocatid@example.com",
            "password": "secret",
            "role": Role.OPERATOR.value,
            "category_id": 99999,
        }
        with pytest.raises(ValidationError, match="valid active category"):
            user_service.create_user(payload)
 
 

class TestGetUser:
 
    def test_returns_existing_user(self, user_service, plain_user):
        fetched = user_service.get_user(plain_user.id)
        assert fetched.id == plain_user.id
 
    def test_raises_not_found_for_unknown_id(self, user_service):
        with pytest.raises(NotFoundError, match="User not found"):
            user_service.get_user(99999)
 
 
class TestListUsers:
 
    def test_returns_empty_list_when_no_users(self, user_service):
        assert user_service.list_users() == []
 
    def test_returns_all_users(self, user_service, plain_user, db_session):
        second = User(
            username="second",
            first_name="B",
            last_name="C",
            email="second@example.com",
            password_hash=hash_password("x"),
            role=Role.CITIZEN,
            is_active=True,
            is_email_verified=True,
        )
        db_session.add(second)
        db_session.commit()
 
        users = user_service.list_users()
        assert len(users) == 2
 
 

class TestUpdateUser:
 
    def test_updates_basic_fields(self, user_service, plain_user):
        updated = user_service.update_user(plain_user.id, {"first_name": "Giuseppe"})
        assert updated.first_name == "Giuseppe"
 
    def test_updates_email_to_new_unique_value(self, user_service, plain_user):
        updated = user_service.update_user(plain_user.id, {"email": "new@example.com"})
        assert updated.email == "new@example.com"
 
    def test_raises_if_username_taken_by_other(self, user_service, plain_user, db_session):
        other = User(
            username="taken",
            first_name="X",
            last_name="Y",
            email="taken@example.com",
            password_hash=hash_password("x"),
            role=Role.CITIZEN,
            is_active=True,
            is_email_verified=True,
        )
        db_session.add(other)
        db_session.commit()
 
        with pytest.raises(ValidationError, match="Username already in use"):
            user_service.update_user(plain_user.id, {"username": "taken"})
 
    def test_same_username_does_not_raise(self, user_service, plain_user):
        updated = user_service.update_user(plain_user.id, {"username": plain_user.username})
        assert updated.username == plain_user.username
 
    def test_raises_if_email_taken_by_other(self, user_service, plain_user, db_session):
        other = User(
            username="other2",
            first_name="X",
            last_name="Y",
            email="other2@example.com",
            password_hash=hash_password("x"),
            role=Role.CITIZEN,
            is_active=True,
            is_email_verified=True,
        )
        db_session.add(other)
        db_session.commit()
 
        with pytest.raises(ValidationError, match="Email already in use"):
            user_service.update_user(plain_user.id, {"email": "other2@example.com"})
 
    def test_promotes_citizen_to_operator(self, user_service, plain_user, active_category):
        updated = user_service.update_user(
            plain_user.id,
            {"role": Role.OPERATOR.value, "category_id": active_category.id},
        )
        assert updated.role == Role.OPERATOR
        assert updated.category_id == active_category.id
 
    def test_demotes_operator_clears_category(self, user_service, db_session, active_category):
        """Passare da OPERATOR a CITIZEN deve azzerare la category_id."""
        op = User(
            username="op_demote",
            first_name="X",
            last_name="Y",
            email="opdemote@example.com",
            password_hash=hash_password("x"),
            role=Role.OPERATOR,
            category_id=active_category.id,
            is_active=True,
            is_email_verified=True,
        )
        db_session.add(op)
        db_session.commit()
 
        updated = user_service.update_user(op.id, {"role": Role.CITIZEN.value})
        assert updated.category_id is None
 
    def test_raises_for_unknown_user_id(self, user_service):
        with pytest.raises(NotFoundError):
            user_service.update_user(99999, {"first_name": "X"})
 
    def test_toggles_is_active(self, user_service, plain_user):
        updated = user_service.update_user(plain_user.id, {"is_active": False})
        assert updated.is_active is False
 
    def test_toggles_email_notifications(self, user_service, plain_user):
        updated = user_service.update_user(
            plain_user.id, {"email_notifications_enabled": False}
        )
        assert updated.email_notifications_enabled is False
 
 
class TestUpdateProfile:
 
    def test_updates_username(self, user_service, plain_user):
        updated = user_service.update_profile(plain_user, username="new_username")
        assert updated.username == "new_username"
 
    def test_username_stripped(self, user_service, plain_user):
        updated = user_service.update_profile(plain_user, username="  trimmed  ")
        assert updated.username == "trimmed"
 
    def test_updates_first_and_last_name(self, user_service, plain_user):
        updated = user_service.update_profile(
            plain_user, first_name="Giovanna", last_name="Neri"
        )
        assert updated.first_name == "Giovanna"
        assert updated.last_name == "Neri"
 
    def test_toggles_email_notifications(self, user_service, plain_user):
        updated = user_service.update_profile(
            plain_user, email_notifications_enabled=False
        )
        assert updated.email_notifications_enabled is False
 
    def test_raises_if_username_taken(self, user_service, plain_user, db_session):
        other = User(
            username="already_taken",
            first_name="X",
            last_name="Y",
            email="at@example.com",
            password_hash=hash_password("x"),
            role=Role.CITIZEN,
            is_active=True,
            is_email_verified=True,
        )
        db_session.add(other)
        db_session.commit()
 
        with pytest.raises(ValidationError, match="Username already in use"):
            user_service.update_profile(plain_user, username="already_taken")
 
    def test_same_username_no_conflict(self, user_service, plain_user):
        updated = user_service.update_profile(plain_user, username=plain_user.username)
        assert updated.username == plain_user.username
 
    def test_profile_picture_saved(self, user_service, plain_user):
        mock_file = MagicMock()
        mock_file.filename = "avatar.png"
 
        updated = user_service.update_profile(plain_user, profile_picture=mock_file)
        assert updated.profile_picture_path == "simulated-file"
 
    def test_profile_picture_without_filename_not_saved(self, user_service, plain_user):
        mock_file = MagicMock()
        mock_file.filename = ""  
 
        updated = user_service.update_profile(plain_user, profile_picture=mock_file)
        assert updated.profile_picture_path is None
 
    def test_no_fields_provided_returns_unchanged_user(self, user_service, plain_user):
        original_username = plain_user.username
        updated = user_service.update_profile(plain_user)
        assert updated.username == original_username
 
 

class TestDeleteAccount:
 
    def test_deletes_user(self, user_service, plain_user, db_session):
        user_id = plain_user.id
        user_service.delete_account(plain_user)
 
        from participium.repositories.user_repository import UserRepository
        repo = UserRepository(db_session)
        assert repo.get_by_id(user_id) is None
 
    def test_anonymises_reports(self, user_service, plain_user, db_session, active_category):

        report = Report(
        reporter_id=plain_user.id,
        is_anonymous=False,
        title="Test",
        description="Test description",
        latitude=45.0,
        longitude=7.0,
        category_id=active_category.id,         
        status=ReportStatus.PENDING_APPROVAL,    
    )
        db_session.add(report)
        db_session.commit()
 
        user_service.delete_account(plain_user)
 
        db_session.expire_all()
        from sqlalchemy import select
        refreshed = db_session.scalars(select(Report).where(Report.id == report.id)).first()
        assert refreshed.reporter_id is None
        assert refreshed.is_anonymous is True
 
    def test_deletes_report_followers(self, user_service, plain_user, db_session):
        follower = ReportFollower(user_id=plain_user.id, report_id=1)
        db_session.add(follower)
        db_session.commit()
 
        user_service.delete_account(plain_user)
 
        from sqlalchemy import select
        remaining = db_session.scalars(
            select(ReportFollower).where(ReportFollower.user_id == plain_user.id)
        ).all()
        assert remaining == []
 
    def test_nullifies_message_sender(self, user_service, plain_user, db_session, active_category):
        """Il sender_id del messaggio deve diventare None dopo la cancellazione."""
        other = User(
            username="receiver",
            first_name="R",
            last_name="R",
            email="receiver@example.com",
            password_hash=hash_password("x"),
            role=Role.CITIZEN,
            is_active=True,
            is_email_verified=True,
        )
        db_session.add(other)
        db_session.flush()
 
        msg = Message(
        sender_id=plain_user.id,
        recipient_id=other.id,
        body="ciao",           
        report_id=1,           
        )   
        db_session.add(msg)
        db_session.commit()
 
        user_service.delete_account(plain_user)
 
        db_session.expire_all()
        from sqlalchemy import select
        refreshed = db_session.scalars(select(Message).where(Message.id == msg.id)).first()
        assert refreshed.sender_id is None
        assert refreshed.recipient_id == other.id 
 
    def test_nullifies_report_status_history(self, user_service, plain_user, db_session, active_category):
        report = Report(
            reporter_id=plain_user.id,
            is_anonymous=False,
            title="Test",
            description="Desc",
            latitude=45.0,
            longitude=7.0,
            category_id=active_category.id,
            status=ReportStatus.PENDING_APPROVAL,
        )
        db_session.add(report)
        db_session.flush()

        history = ReportStatusHistory(
            changed_by_id=plain_user.id,
            report_id=report.id,                     
            new_status=ReportStatus.PENDING_APPROVAL, 
        )
        db_session.add(history)
        db_session.commit()
 
        user_service.delete_account(plain_user)
 
        db_session.expire_all()
        from sqlalchemy import select
        refreshed = db_session.scalars(
            select(ReportStatusHistory).where(ReportStatusHistory.id == history.id)
        ).first()
        assert refreshed.changed_by_id is None
 