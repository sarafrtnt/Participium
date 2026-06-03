from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.enums import Role
from participium.models.message import Message
from participium.models.report import Report, ReportFollower, ReportStatusHistory
from participium.models.user import User
from participium.services.user_service import UserService


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def user_repository():
    return MagicMock()


@pytest.fixture
def category_repository():
    return MagicMock()


@pytest.fixture
def token_repository():
    return MagicMock()


@pytest.fixture
def notification_repository():
    return MagicMock()


@pytest.fixture
def storage_service():
    return MagicMock()


@pytest.fixture
def user_service(
    session,
    user_repository,
    category_repository,
    token_repository,
    notification_repository,
    storage_service,
):
    return UserService(
        session=session,
        user_repository=user_repository,
        category_repository=category_repository,
        token_repository=token_repository,
        notification_repository=notification_repository,
        storage_service=storage_service,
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
    def test_get_user_returns_user(self, user_service, user_repository, citizen):
        user_repository.get_by_id.return_value = citizen

        result = user_service.get_user(1)

        assert result == citizen
        user_repository.get_by_id.assert_called_once_with(1)

    def test_get_user_raises_not_found(self, user_service, user_repository):
        user_repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="User not found."):
            user_service.get_user(999)

        user_repository.get_by_id.assert_called_once_with(999)


class TestListUsers:
    @pytest.mark.parametrize(
        "users",
        [
            pytest.param([], id="empty"),
            pytest.param(["user1", "user2"], id="non-empty"),
        ],
    )
    def test_list_users_returns_repository_result(
        self,
        user_service,
        user_repository,
        users,
    ):
        user_repository.list_all.return_value = users

        result = user_service.list_users()

        assert result == users
        user_repository.list_all.assert_called_once_with()


class TestDeleteAccount:
    def _setup_scalars(
        self,
        session,
        reports,
        followers,
        messages,
        histories,
    ):
        session.scalars.side_effect = [
            iter(reports),
            iter(followers),
            iter(messages),
            iter(histories),
        ]

    def _setup_empty_external_entities(
        self,
        notification_repository,
        token_repository,
    ):
        notification_repository.list_for_user.return_value = []
        token_repository.list_for_user.return_value = []

    def test_delete_account_with_no_related_entities(
        self,
        user_service,
        session,
        user_repository,
        notification_repository,
        token_repository,
        citizen,
    ):
        self._setup_scalars(
            session=session,
            reports=[],
            followers=[],
            messages=[],
            histories=[],
        )
        self._setup_empty_external_entities(
            notification_repository,
            token_repository,
        )

        result = user_service.delete_account(citizen)

        assert result is None
        user_repository.delete.assert_called_once_with(citizen)
        session.commit.assert_called_once_with()

    def test_delete_account_anonymizes_reports(
        self,
        user_service,
        session,
        notification_repository,
        token_repository,
        citizen,
    ):
        report = MagicMock(spec=Report)
        report.reporter_id = citizen.id
        report.is_anonymous = False

        self._setup_scalars(
            session=session,
            reports=[report],
            followers=[],
            messages=[],
            histories=[],
        )
        self._setup_empty_external_entities(
            notification_repository,
            token_repository,
        )

        user_service.delete_account(citizen)

        assert report.reporter_id is None
        assert report.is_anonymous is True

    def test_delete_account_removes_followers(
        self,
        user_service,
        session,
        notification_repository,
        token_repository,
        citizen,
    ):
        follower = MagicMock(spec=ReportFollower)

        self._setup_scalars(
            session=session,
            reports=[],
            followers=[follower],
            messages=[],
            histories=[],
        )
        self._setup_empty_external_entities(
            notification_repository,
            token_repository,
        )

        user_service.delete_account(citizen)

        session.delete.assert_any_call(follower)

    @pytest.mark.parametrize(
        ("sender_id", "recipient_id", "expected_sender_id", "expected_recipient_id"),
        [
            pytest.param(1, 99, None, 99, id="sender"),
            pytest.param(99, 1, 99, None, id="recipient"),
            pytest.param(1, 1, None, None, id="sender-and-recipient"),
        ],
    )
    def test_delete_account_nullifies_message_references(
        self,
        user_service,
        session,
        notification_repository,
        token_repository,
        citizen,
        sender_id,
        recipient_id,
        expected_sender_id,
        expected_recipient_id,
    ):
        message = MagicMock(spec=Message)
        message.sender_id = sender_id
        message.recipient_id = recipient_id

        self._setup_scalars(
            session=session,
            reports=[],
            followers=[],
            messages=[message],
            histories=[],
        )
        self._setup_empty_external_entities(
            notification_repository,
            token_repository,
        )

        user_service.delete_account(citizen)

        assert message.sender_id == expected_sender_id
        assert message.recipient_id == expected_recipient_id

    def test_delete_account_nullifies_status_history_references(
        self,
        user_service,
        session,
        notification_repository,
        token_repository,
        citizen,
    ):
        history = MagicMock(spec=ReportStatusHistory)
        history.changed_by_id = citizen.id

        self._setup_scalars(
            session=session,
            reports=[],
            followers=[],
            messages=[],
            histories=[history],
        )
        self._setup_empty_external_entities(
            notification_repository,
            token_repository,
        )

        user_service.delete_account(citizen)

        assert history.changed_by_id is None

    def test_delete_account_removes_notifications(
        self,
        user_service,
        session,
        notification_repository,
        token_repository,
        citizen,
    ):
        notification = MagicMock()

        self._setup_scalars(
            session=session,
            reports=[],
            followers=[],
            messages=[],
            histories=[],
        )
        notification_repository.list_for_user.return_value = [notification]
        token_repository.list_for_user.return_value = []

        user_service.delete_account(citizen)

        notification_repository.list_for_user.assert_called_once_with(citizen.id)
        session.delete.assert_any_call(notification)

    def test_delete_account_removes_tokens(
        self,
        user_service,
        session,
        notification_repository,
        token_repository,
        citizen,
    ):
        token = MagicMock()

        self._setup_scalars(
            session=session,
            reports=[],
            followers=[],
            messages=[],
            histories=[],
        )
        notification_repository.list_for_user.return_value = []
        token_repository.list_for_user.return_value = [token]

        user_service.delete_account(citizen)

        token_repository.list_for_user.assert_called_once_with(citizen.id)
        session.delete.assert_any_call(token)

    def test_delete_account_full_flow(
        self,
        user_service,
        session,
        user_repository,
        notification_repository,
        token_repository,
        citizen,
    ):
        report = MagicMock(spec=Report)
        report.reporter_id = citizen.id
        report.is_anonymous = False

        follower = MagicMock(spec=ReportFollower)

        message = MagicMock(spec=Message)
        message.sender_id = citizen.id
        message.recipient_id = 99

        history = MagicMock(spec=ReportStatusHistory)
        history.changed_by_id = citizen.id

        notification = MagicMock()
        token = MagicMock()

        self._setup_scalars(
            session=session,
            reports=[report],
            followers=[follower],
            messages=[message],
            histories=[history],
        )
        notification_repository.list_for_user.return_value = [notification]
        token_repository.list_for_user.return_value = [token]

        user_service.delete_account(citizen)

        assert report.reporter_id is None
        assert report.is_anonymous is True
        assert message.sender_id is None
        assert message.recipient_id == 99
        assert history.changed_by_id is None

        session.delete.assert_any_call(follower)
        session.delete.assert_any_call(notification)
        session.delete.assert_any_call(token)
        user_repository.delete.assert_called_once_with(citizen)
        session.commit.assert_called_once_with()


class TestCreateUser:
    BASE_PAYLOAD = {
        "username": "nuovo.utente",
        "first_name": "Nuovo",
        "last_name": "Utente",
        "email": "nuovo@example.com",
        "password": "secret123",
        "role": "citizen",
    }

    def _payload(self, **overrides):
        return {
            **self.BASE_PAYLOAD,
            **overrides,
        }

    def _no_conflicts(self, user_repository):
        user_repository.get_by_username.return_value = None
        user_repository.get_by_email.return_value = None

    @pytest.mark.parametrize(
        "missing_field",
        [
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "role",
        ],
    )
    def test_create_user_missing_required_field_raises_validation_error(
        self,
        user_service,
        missing_field,
    ):
        payload = {
            key: value
            for key, value in self.BASE_PAYLOAD.items()
            if key != missing_field
        }

        with pytest.raises(ValidationError, match="Missing required fields"):
            user_service.create_user(payload)

    def test_create_user_all_required_fields_missing_raises_validation_error(
        self,
        user_service,
    ):
        with pytest.raises(ValidationError, match="Missing required fields"):
            user_service.create_user({})

    def test_create_user_duplicate_username_raises_validation_error(
        self,
        user_service,
        user_repository,
    ):
        user_repository.get_by_username.return_value = MagicMock()

        with pytest.raises(ValidationError, match="Username already in use."):
            user_service.create_user(self._payload())

        user_repository.add.assert_not_called()

    def test_create_user_duplicate_email_raises_validation_error(
        self,
        user_service,
        user_repository,
    ):
        user_repository.get_by_username.return_value = None
        user_repository.get_by_email.return_value = MagicMock()

        with pytest.raises(ValidationError, match="Email already in use."):
            user_service.create_user(self._payload())

        user_repository.add.assert_not_called()

    def test_create_user_invalid_role_raises_validation_error(
        self,
        user_service,
        user_repository,
    ):
        self._no_conflicts(user_repository)

        with pytest.raises(ValidationError, match="Invalid user role."):
            user_service.create_user(
                self._payload(role="superadmin"),
            )

    def test_create_operator_without_category_raises_validation_error(
        self,
        user_service,
        user_repository,
    ):
        self._no_conflicts(user_repository)

        with pytest.raises(ValidationError, match="Operator category is required."):
            user_service.create_user(
                self._payload(role="operator"),
            )

    def test_create_operator_with_inactive_category_raises_validation_error(
        self,
        user_service,
        user_repository,
        category_repository,
    ):
        self._no_conflicts(user_repository)

        category = MagicMock()
        category.is_active = False
        category_repository.get_by_id.return_value = category

        with pytest.raises(
            ValidationError,
            match="A valid active category is required for operators.",
        ):
            user_service.create_user(
                self._payload(role="operator", category_id=5),
            )

    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_citizen_success_uses_defaults(
        self,
        hash_password_mock,
        user_service,
        user_repository,
        session,
    ):
        self._no_conflicts(user_repository)

        result = user_service.create_user(self._payload())

        assert isinstance(result, User)
        assert result.username == "nuovo.utente"
        assert result.first_name == "Nuovo"
        assert result.last_name == "Utente"
        assert result.email == "nuovo@example.com"
        assert result.password_hash == "hashed"
        assert result.role == Role.CITIZEN
        assert result.category_id is None
        assert result.is_active is True
        assert result.is_email_verified is True
        assert result.email_notifications_enabled is True

        hash_password_mock.assert_called_once_with("secret123")
        user_repository.add.assert_called_once_with(result)
        session.commit.assert_called_once_with()

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            pytest.param("is_active", False, id="inactive"),
            pytest.param(
                "email_notifications_enabled",
                False,
                id="notifications-disabled",
            ),
        ],
    )
    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_user_accepts_boolean_overrides(
        self,
        hash_password_mock,
        user_service,
        user_repository,
        field,
        value,
    ):
        self._no_conflicts(user_repository)

        result = user_service.create_user(
            self._payload(**{field: value}),
        )

        assert getattr(result, field) is value
        hash_password_mock.assert_called_once_with("secret123")

    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_operator_with_valid_category(
        self,
        hash_password_mock,
        user_service,
        user_repository,
        category_repository,
        session,
    ):
        self._no_conflicts(user_repository)

        category = MagicMock()
        category.id = 5
        category.is_active = True
        category_repository.get_by_id.return_value = category

        result = user_service.create_user(
            self._payload(role="operator", category_id=5),
        )

        assert result.role == Role.OPERATOR
        assert result.category_id == 5
        hash_password_mock.assert_called_once_with("secret123")
        category_repository.get_by_id.assert_called_once_with(5)
        user_repository.add.assert_called_once_with(result)
        session.commit.assert_called_once_with()

    @patch("participium.services.user_service.hash_password", return_value="hashed")
    def test_create_user_strips_names_and_lowercases_email(
        self,
        hash_password_mock,
        user_service,
        user_repository,
    ):
        self._no_conflicts(user_repository)

        result = user_service.create_user(
            self._payload(
                username="  mario  ",
                first_name="  Mario  ",
                last_name="  Rossi  ",
                email="  MARIO@Example.COM  ",
            )
        )

        assert result.username == "mario"
        assert result.first_name == "Mario"
        assert result.last_name == "Rossi"
        assert result.email == "mario@example.com"
        hash_password_mock.assert_called_once_with("secret123")


class TestParseRole:
    @pytest.mark.parametrize(
        ("role_value", "expected"),
        [
            pytest.param("citizen", Role.CITIZEN, id="citizen"),
            pytest.param("operator", Role.OPERATOR, id="operator"),
            pytest.param("admin", Role.ADMIN, id="admin"),
        ],
    )
    def test_parse_role_returns_valid_role(
        self,
        user_service,
        role_value,
        expected,
    ):
        result = user_service._parse_role(role_value)

        assert result == expected

    def test_parse_role_invalid_value_raises_validation_error(self, user_service):
        with pytest.raises(ValidationError, match="Invalid user role."):
            user_service._parse_role("superadmin")


class TestResolveOperatorCategory:
    def test_non_operator_role_returns_none(self, user_service):
        result = user_service._resolve_operator_category(
            Role.CITIZEN,
            99,
        )

        assert result is None

    @pytest.mark.parametrize(
        "category_id",
        [
            pytest.param(None, id="none"),
            pytest.param("", id="empty-string"),
        ],
    )
    def test_operator_missing_category_raises_validation_error(
        self,
        user_service,
        category_id,
    ):
        with pytest.raises(ValidationError, match="Operator category is required."):
            user_service._resolve_operator_category(
                Role.OPERATOR,
                category_id,
            )

    @pytest.mark.parametrize(
        "category_id",
        [
            pytest.param("abc", id="string"),
            pytest.param(object(), id="object"),
        ],
    )
    def test_operator_malformed_category_raises_validation_error(
        self,
        user_service,
        category_id,
    ):
        with pytest.raises(
            ValidationError,
            match="A valid active category is required for operators.",
        ):
            user_service._resolve_operator_category(
                Role.OPERATOR,
                category_id,
            )

    @pytest.mark.parametrize(
        "category",
        [
            pytest.param(None, id="not-found"),
            pytest.param(MagicMock(is_active=False), id="inactive"),
        ],
    )
    def test_operator_invalid_category_raises_validation_error(
        self,
        user_service,
        category_repository,
        category,
    ):
        category_repository.get_by_id.return_value = category

        with pytest.raises(
            ValidationError,
            match="A valid active category is required for operators.",
        ):
            user_service._resolve_operator_category(
                Role.OPERATOR,
                5,
            )

        category_repository.get_by_id.assert_called_once_with(5)

    def test_operator_valid_category_returns_category(
        self,
        user_service,
        category_repository,
    ):
        category = MagicMock()
        category.id = 5
        category.is_active = True

        category_repository.get_by_id.return_value = category

        result = user_service._resolve_operator_category(
            Role.OPERATOR,
            "5",
        )

        assert result == category
        category_repository.get_by_id.assert_called_once_with(5)