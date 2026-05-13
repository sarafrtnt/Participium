from __future__ import annotations

import io

import pytest
from unittest.mock import MagicMock, patch
from werkzeug.datastructures import FileStorage

from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.enums import Role
from participium.models.message import Message
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.models.user import User
from participium.services.user_service import UserService


def make_file(
    filename: str = "avatar.png",
    content_type: str = "image/png",
) -> FileStorage:
    return FileStorage(
        stream=io.BytesIO(b"fake-image-bytes"),
        filename=filename,
        content_type=content_type,
    )


@pytest.fixture
def mock_session():
    return MagicMock()


@pytest.fixture
def mock_user_repo():
    return MagicMock()


@pytest.fixture
def mock_category_repo():
    return MagicMock()


@pytest.fixture
def mock_token_repo():
    return MagicMock()


@pytest.fixture
def mock_notification_repo():
    return MagicMock()


@pytest.fixture
def mock_storage():
    storage = MagicMock()
    storage.save.return_value = "path/to/avatar.png"
    return storage


@pytest.fixture
def user_service(
    mock_session,
    mock_user_repo,
    mock_category_repo,
    mock_token_repo,
    mock_notification_repo,
    mock_storage,
):
    return UserService(
        session=mock_session,
        user_repository=mock_user_repo,
        category_repository=mock_category_repo,
        token_repository=mock_token_repo,
        notification_repository=mock_notification_repo,
        storage_service=mock_storage,
    )


@pytest.fixture
def citizen():
    return User(
        id=1,
        username="mario.rossi",
        first_name="Mario",
        last_name="Rossi",
        email="mario@example.com",
        password_hash="hashed",
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
        category_id=None,
    )


@pytest.fixture
def operator():
    return User(
        id=2,
        username="op.verde",
        first_name="Op",
        last_name="Verde",
        email="op@example.com",
        password_hash="hashed",
        role=Role.OPERATOR,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
        category_id=10,
    )


class TestGetUser:
    def test_found(self, user_service, mock_user_repo, citizen):
        mock_user_repo.get_by_id.return_value = citizen

        result = user_service.get_user(1)

        assert result is citizen

    def test_not_found_raises(self, user_service, mock_user_repo):
        mock_user_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            user_service.get_user(999)


class TestListUsers:
    @pytest.mark.parametrize("users", [
        pytest.param([],               id="empty"),
        pytest.param(["a", "b", "c"], id="non-empty"),
    ])
    def test_returns_whatever_repo_gives(
        self, user_service, mock_user_repo, users
    ):
        mock_user_repo.list_all.return_value = users

        result = user_service.list_users()

        assert result == users


class TestUpdateProfile:

    # ── Branch A ──────────────────────────────────────────────────────────────
    def test_username_conflict_raises(
        self, user_service, mock_user_repo, citizen
    ):
        mock_user_repo.get_by_username.return_value = MagicMock(id=99)

        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.update_profile(user=citizen, username="taken")

    # ── Branch B ──────────────────────────────────────────────────────────────
    def test_username_new_valid_stripped(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        mock_user_repo.get_by_username.return_value = None

        result = user_service.update_profile(
            user=citizen, username="  nuovo.nome  "
        )

        assert result.username == "nuovo.nome"
        mock_session.commit.assert_called_once()

    # ── Branch C ──────────────────────────────────────────────────────────────
    def test_username_same_as_current_no_repo_call(
        self, user_service, mock_user_repo, citizen
    ):
        result = user_service.update_profile(
            user=citizen, username="mario.rossi"
        )

        mock_user_repo.get_by_username.assert_not_called()
        assert result.username == "mario.rossi"

    # ── Branch D ──────────────────────────────────────────────────────────────
    def test_username_none_unchanged(self, user_service, citizen):
        result = user_service.update_profile(user=citizen, username=None)

        assert result.username == "mario.rossi"

    @pytest.mark.parametrize(("field", "value", "expected"), [
        ("first_name", "  Luigi  ",   "Luigi"),
        ("last_name",  "  Bianchi  ", "Bianchi"),
    ])
    def test_name_field_updated_with_strip(
        self, user_service, citizen, field, value, expected
    ):
        result = user_service.update_profile(user=citizen, **{field: value})

        assert getattr(result, field) == expected

    @pytest.mark.parametrize(("field", "original"), [
        ("first_name", "Mario"),
        ("last_name",  "Rossi"),
    ])
    def test_name_field_none_unchanged(
        self, user_service, citizen, field, original
    ):
        result = user_service.update_profile(user=citizen, **{field: None})

        assert getattr(result, field) == original


    @pytest.mark.parametrize("value", [True, False])
    def test_notifications_updated(self, user_service, citizen, value):
        result = user_service.update_profile(
            user=citizen, email_notifications_enabled=value
        )

        assert result.email_notifications_enabled is value

    def test_notifications_none_unchanged(self, user_service, citizen):
        result = user_service.update_profile(
            user=citizen, email_notifications_enabled=None
        )

        assert result.email_notifications_enabled is True

    def test_profile_picture_saved(
        self, user_service, mock_storage, citizen
    ):
        mock_storage.save.return_value = "uploads/mario.png"

        result = user_service.update_profile(
            user=citizen, profile_picture=make_file("mario.png")
        )

        assert result.profile_picture_path == "uploads/mario.png"
        mock_storage.save.assert_called_once()

    @pytest.mark.parametrize(("picture", "reason"), [
        pytest.param(
            None,
            "picture is None",
            id="none",
        ),
        pytest.param(
            FileStorage(stream=io.BytesIO(b""), filename=""),
            "filename is empty string",
            id="empty-filename",
        ),
    ])
    def test_profile_picture_storage_not_called(
        self, user_service, mock_storage, citizen, picture, reason
    ):
        user_service.update_profile(user=citizen, profile_picture=picture)

        mock_storage.save.assert_not_called()

    def test_commit_always_called(self, user_service, mock_session, citizen):
        user_service.update_profile(user=citizen)

        mock_session.commit.assert_called_once()

    def test_all_fields_updated(
        self,
        user_service,
        mock_user_repo,
        mock_session,
        mock_storage,
        citizen,
    ):
        mock_user_repo.get_by_username.return_value = None
        mock_storage.save.return_value = "path/av.png"

        result = user_service.update_profile(
            user=citizen,
            username="new.username",
            first_name="Luigi",
            last_name="Bianchi",
            email_notifications_enabled=False,
            profile_picture=make_file("av.png"),
        )

        assert result.id == citizen.id
        assert result.username == "new.username"
        assert result.first_name == "Luigi"
        assert result.last_name == "Bianchi"
        assert result.email_notifications_enabled is False
        assert result.profile_picture_path == "path/av.png"
        mock_session.commit.assert_called_once()



class TestDeleteAccount:

    def _setup_scalars(
        self, mock_session, reports, followers, messages, histories
    ):
        mock_session.scalars.side_effect = [
            iter(reports),
            iter(followers),
            iter(messages),
            iter(histories),
        ]

    def _empty_externals(self, user_service):
        user_service.notification_repository.list_for_user.return_value = []
        user_service.token_repository.list_for_user.return_value = []

    def test_no_related_entities(
        self, user_service, mock_session, mock_user_repo, citizen
    ):
        self._setup_scalars(mock_session, [], [], [], [])
        self._empty_externals(user_service)

        user_service.delete_account(citizen)

        mock_user_repo.delete.assert_called_once_with(citizen)
        mock_session.commit.assert_called_once()

    def test_anonymizes_reports(self, user_service, mock_session, citizen):
        report = MagicMock(spec=Report, reporter_id=citizen.id, is_anonymous=False)
        self._setup_scalars(mock_session, [report], [], [], [])
        self._empty_externals(user_service)

        user_service.delete_account(citizen)

        assert report.reporter_id is None
        assert report.is_anonymous is True

    def test_removes_followers(self, user_service, mock_session, citizen):
        follower = MagicMock(spec=ReportFollower)
        self._setup_scalars(mock_session, [], [follower], [], [])
        self._empty_externals(user_service)

        user_service.delete_account(citizen)

        mock_session.delete.assert_any_call(follower)


    @pytest.mark.parametrize(
        ("sender_id", "recipient_id", "exp_sender", "exp_recipient"),
        [
            pytest.param(1,  99, None, 99,   id="only-sender"),    # Branch C
            pytest.param(99, 1,  99,  None,  id="only-recipient"), # Branch D
            pytest.param(1,  1,  None, None, id="self-message"),   # Branch C+D
        ],
    )
    def test_nullifies_message_fields(
        self,
        user_service,
        mock_session,
        citizen,
        sender_id,
        recipient_id,
        exp_sender,
        exp_recipient,
    ):
        msg = MagicMock(spec=Message, sender_id=sender_id, recipient_id=recipient_id)
        self._setup_scalars(mock_session, [], [], [msg], [])
        self._empty_externals(user_service)

        user_service.delete_account(citizen)

        assert msg.sender_id == exp_sender
        assert msg.recipient_id == exp_recipient

    def test_nullifies_status_history(self, user_service, mock_session, citizen):
        history = MagicMock(spec=ReportStatusHistory, changed_by_id=citizen.id)
        self._setup_scalars(mock_session, [], [], [], [history])
        self._empty_externals(user_service)

        user_service.delete_account(citizen)

        assert history.changed_by_id is None

    @pytest.mark.parametrize("entity_type", [
        pytest.param("notification", id="notification"),
        pytest.param("token",        id="token"),
    ])
    def test_removes_external_entities(
        self, user_service, mock_session, citizen, entity_type
    ):
        entity = MagicMock()
        self._setup_scalars(mock_session, [], [], [], [])

        if entity_type == "notification":
            user_service.notification_repository.list_for_user.return_value = [entity]
            user_service.token_repository.list_for_user.return_value = []
        else:
            user_service.notification_repository.list_for_user.return_value = []
            user_service.token_repository.list_for_user.return_value = [entity]

        user_service.delete_account(citizen)

        mock_session.delete.assert_any_call(entity)

    def test_full_delete(
        self, user_service, mock_session, mock_user_repo, citizen
    ):
        report   = MagicMock(spec=Report, reporter_id=citizen.id, is_anonymous=False)
        follower = MagicMock(spec=ReportFollower)
        msg      = MagicMock(spec=Message, sender_id=citizen.id, recipient_id=99)
        history  = MagicMock(spec=ReportStatusHistory, changed_by_id=citizen.id)
        notif    = MagicMock()
        token    = MagicMock()

        self._setup_scalars(mock_session, [report], [follower], [msg], [history])
        user_service.notification_repository.list_for_user.return_value = [notif]
        user_service.token_repository.list_for_user.return_value = [token]

        user_service.delete_account(citizen)

        assert report.reporter_id is None
        assert report.is_anonymous is True
        assert msg.sender_id is None
        assert history.changed_by_id is None
        mock_session.delete.assert_any_call(follower)
        mock_session.delete.assert_any_call(notif)
        mock_session.delete.assert_any_call(token)
        mock_user_repo.delete.assert_called_once_with(citizen)
        mock_session.commit.assert_called_once()



class TestCreateUser:
    BASE_PAYLOAD = {
        "username":   "nuovo.utente",
        "first_name": "Nuovo",
        "last_name":  "Utente",
        "email":      "nuovo@example.com",
        "password":   "secret123",
        "role":       "citizen",
    }

    def _payload(self, **overrides) -> dict:
        return {**self.BASE_PAYLOAD, **overrides}

    def _no_conflicts(self, mock_user_repo):
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = None


    @pytest.mark.parametrize("missing_field", [
        "username", "first_name", "last_name", "email", "password", "role",
    ])
    def test_missing_required_field_raises(self, user_service, missing_field):
        payload = {
            k: v for k, v in self.BASE_PAYLOAD.items() if k != missing_field
        }

        with pytest.raises(ValidationError, match="Missing required fields"):
            user_service.create_user(payload)

    def test_all_fields_missing_raises(self, user_service):
        with pytest.raises(ValidationError, match="Missing required fields"):
            user_service.create_user({})

    def test_username_taken_raises(self, user_service, mock_user_repo):
        mock_user_repo.get_by_username.return_value = MagicMock()

        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.create_user(self._payload())

    def test_email_taken_raises(self, user_service, mock_user_repo):
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = MagicMock()

        with pytest.raises(ValidationError, match="Email already in use."):
            user_service.create_user(self._payload())

    def test_invalid_role_raises(self, user_service, mock_user_repo):
        self._no_conflicts(mock_user_repo)

        with pytest.raises(ValidationError, match="Invalid user role."):
            user_service.create_user(self._payload(role="superadmin"))

    def test_operator_without_category_raises(self, user_service, mock_user_repo):
        self._no_conflicts(mock_user_repo)

        with pytest.raises(ValidationError, match="Operator category is required."):
            user_service.create_user(self._payload(role="operator"))

    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_citizen_defaults(
        self, _, user_service, mock_user_repo, mock_session
    ):
        self._no_conflicts(mock_user_repo)

        result = user_service.create_user(self._payload())

        assert result.is_active is True
        assert result.email_notifications_enabled is True
        assert result.is_email_verified is True
        assert result.role == Role.CITIZEN
        mock_session.commit.assert_called_once()


    @pytest.mark.parametrize(("field", "value"), [
        pytest.param("is_active",                   False, id="inactive"),
        pytest.param("email_notifications_enabled", False, id="notifications-off"),
    ])
    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_user_boolean_override(
        self, _, user_service, mock_user_repo, field, value
    ):
        self._no_conflicts(mock_user_repo)

        result = user_service.create_user(self._payload(**{field: value}))

        assert getattr(result, field) is value

    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_operator_with_valid_category(
        self, _, user_service, mock_user_repo, mock_category_repo, mock_session
    ):
        self._no_conflicts(mock_user_repo)
        mock_category_repo.get_by_id.return_value = MagicMock(id=5, is_active=True)

        result = user_service.create_user(
            self._payload(role="operator", category_id=5)
        )

        assert result.role == Role.OPERATOR
        assert result.category_id == 5
        mock_session.commit.assert_called_once()

    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_strips_and_lowercases(self, _, user_service, mock_user_repo):
        self._no_conflicts(mock_user_repo)

        result = user_service.create_user(
            self._payload(username="  mario  ", email="  MARIO@Example.COM  ")
        )

        assert result.username == "mario"
        assert result.email == "mario@example.com"



class TestUpdateUser:

    def _found(self, mock_user_repo, user):
        mock_user_repo.get_by_id.return_value = user

    def test_user_not_found_raises(self, user_service, mock_user_repo):
        mock_user_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            user_service.update_user(999, {})

    def test_username_conflict_raises(self, user_service, mock_user_repo, citizen):
        self._found(mock_user_repo, citizen)
        mock_user_repo.get_by_username.return_value = MagicMock(id=99)

        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.update_user(1, {"username": "taken"})

    def test_same_username_no_conflict(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)
        mock_user_repo.get_by_username.return_value = None

        result = user_service.update_user(1, {"username": citizen.username})

        assert result.username == citizen.username
        mock_session.commit.assert_called_once()

    def test_email_conflict_raises(self, user_service, mock_user_repo, citizen):
        self._found(mock_user_repo, citizen)
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = MagicMock(id=99)

        with pytest.raises(ValidationError, match="Email already in use."):
            user_service.update_user(1, {"email": "taken@example.com"})

    def test_same_email_no_conflict(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)
        mock_user_repo.get_by_email.return_value = None

        result = user_service.update_user(1, {"email": citizen.email})

        assert result.email == citizen.email
        mock_session.commit.assert_called_once()

    def test_empty_payload_no_changes(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)

        result = user_service.update_user(1, {})

        assert result.username == "mario.rossi"
        mock_session.commit.assert_called_once()


    @pytest.mark.parametrize(("field", "raw", "expected"), [
        pytest.param("username",   "  nuovo  ",             "nuovo",             id="username"),
        pytest.param("first_name", "  Luigi  ",             "Luigi",             id="first_name"),
        pytest.param("last_name",  "  Bianchi  ",           "Bianchi",           id="last_name"),
        pytest.param("email",      "  luigi@example.com  ", "luigi@example.com", id="email"),
    ])
    def test_string_fields_stripped(
        self,
        user_service,
        mock_user_repo,
        mock_session,
        citizen,
        field,
        raw,
        expected,
    ):
        self._found(mock_user_repo, citizen)
        mock_user_repo.get_by_username.return_value = None
        mock_user_repo.get_by_email.return_value = None

        result = user_service.update_user(1, {field: raw})

        assert getattr(result, field) == expected

    def test_role_updated(
        self, user_service, mock_user_repo, mock_category_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)
        mock_category_repo.get_by_id.return_value = MagicMock(id=7, is_active=True)

        result = user_service.update_user(1, {"role": "operator", "category_id": 7})

        assert result.role == Role.OPERATOR
        assert result.category_id == 7

    def test_invalid_role_raises(self, user_service, mock_user_repo, citizen):
        self._found(mock_user_repo, citizen)

        with pytest.raises(ValidationError, match="Invalid user role."):
            user_service.update_user(1, {"role": "superadmin"})

    def test_citizen_with_category_id_clears_it(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)

        result = user_service.update_user(1, {"role": "citizen", "category_id": 5})

        assert result.category_id is None

    def test_operator_with_valid_category(
        self, user_service, mock_user_repo, mock_category_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)
        mock_category_repo.get_by_id.return_value = MagicMock(id=10, is_active=True)

        result = user_service.update_user(
            1, {"role": "operator", "category_id": 10}
        )

        assert result.category_id == 10

    def test_category_id_without_role_uses_current_role(
        self, user_service, mock_user_repo, mock_category_repo, mock_session, operator
    ):
        """Solo category_id nel payload: usa il ruolo corrente (OPERATOR)."""
        self._found(mock_user_repo, operator)
        mock_category_repo.get_by_id.return_value = MagicMock(id=20, is_active=True)

        result = user_service.update_user(1, {"category_id": 20})

        assert result.category_id == 20

    @pytest.mark.parametrize("value", [
        pytest.param(True,  id="activate"),
        pytest.param(False, id="deactivate"),
    ])
    def test_is_active_updated(
        self, user_service, mock_user_repo, mock_session, citizen, value
    ):
        citizen.is_active = not value
        self._found(mock_user_repo, citizen)

        result = user_service.update_user(1, {"is_active": value})

        assert result.is_active is value

    def test_is_active_absent_unchanged(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)

        result = user_service.update_user(1, {})

        assert result.is_active is True


    @pytest.mark.parametrize("value", [
        pytest.param(True,  id="enable"),
        pytest.param(False, id="disable"),
    ])
    def test_email_notifications_updated(
        self, user_service, mock_user_repo, mock_session, citizen, value
    ):
        citizen.email_notifications_enabled = not value
        self._found(mock_user_repo, citizen)

        result = user_service.update_user(
            1, {"email_notifications_enabled": value}
        )

        assert result.email_notifications_enabled is value

    def test_email_notifications_absent_unchanged(
        self, user_service, mock_user_repo, mock_session, citizen
    ):
        self._found(mock_user_repo, citizen)

        result = user_service.update_user(1, {})

        assert result.email_notifications_enabled is True



class TestParseRole:
    @pytest.mark.parametrize(("role_str", "expected"), [
        pytest.param("citizen",  Role.CITIZEN,  id="citizen"),
        pytest.param("operator", Role.OPERATOR, id="operator"),
    ])
    def test_valid_role_returned(self, user_service, role_str, expected):
        assert user_service._parse_role(role_str) == expected

    def test_invalid_role_raises(self, user_service):
        with pytest.raises(ValidationError, match="Invalid user role."):
            user_service._parse_role("superadmin")



class TestResolveOperatorCategory:

    def test_non_operator_returns_none(self, user_service):
        assert user_service._resolve_operator_category(Role.CITIZEN, 99) is None

    @pytest.mark.parametrize("category_id", [
        pytest.param(None, id="none"),
        pytest.param("",   id="empty-string"),
    ])
    def test_operator_missing_category_raises(self, user_service, category_id):
        with pytest.raises(ValidationError, match="Operator category is required."):
            user_service._resolve_operator_category(Role.OPERATOR, category_id)

    def test_operator_non_integer_category_raises(self, user_service):
        with pytest.raises(
            ValidationError,
            match="A valid active category is required for operators.",
        ):
            user_service._resolve_operator_category(Role.OPERATOR, "abc")


    @pytest.mark.parametrize(("repo_return", "reason"), [
        pytest.param(None,                       "not-found", id="not-found"),
        pytest.param(MagicMock(is_active=False), "inactive",  id="inactive"),
    ])
    def test_operator_invalid_category_raises(
        self, user_service, mock_category_repo, repo_return, reason
    ):
        mock_category_repo.get_by_id.return_value = repo_return

        with pytest.raises(
            ValidationError,
            match="A valid active category is required for operators.",
        ):
            user_service._resolve_operator_category(Role.OPERATOR, 1)

    def test_operator_valid_category_returned(
        self, user_service, mock_category_repo
    ):
        category = MagicMock(id=5, is_active=True)
        mock_category_repo.get_by_id.return_value = category

        result = user_service._resolve_operator_category(Role.OPERATOR, 5)

        assert result is category
