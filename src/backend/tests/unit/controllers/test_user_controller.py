from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.controllers.user_controller import UserController


@pytest.fixture
def user_service():
    return MagicMock()


@pytest.fixture
def notification_service():
    return MagicMock()


@pytest.fixture
def controller(user_service, notification_service):
    return UserController(
        user_service=user_service,
        notification_service=notification_service,
    )


def test_update_profile_delegates_to_user_service(controller, user_service):
    user = MagicMock()
    profile_picture = MagicMock()
    user_service.update_profile.return_value = "updated_user"

    result = controller.update_profile(
        user=user,
        username="new_user",
        first_name="Mario",
        last_name="Rossi",
        email_notifications_enabled=True,
        profile_picture=profile_picture,
    )

    assert result == "updated_user"
    user_service.update_profile.assert_called_once_with(
        user=user,
        username="new_user",
        first_name="Mario",
        last_name="Rossi",
        email_notifications_enabled=True,
        profile_picture=profile_picture,
    )


def test_update_profile_uses_default_arguments(controller, user_service):
    user = MagicMock()
    user_service.update_profile.return_value = "updated_user"

    result = controller.update_profile(user=user)

    assert result == "updated_user"
    user_service.update_profile.assert_called_once_with(
        user=user,
        username=None,
        first_name=None,
        last_name=None,
        email_notifications_enabled=None,
        profile_picture=None,
    )


def test_delete_account_delegates_to_user_service(controller, user_service):
    user = MagicMock()

    result = controller.delete_account(user)

    assert result is None
    user_service.delete_account.assert_called_once_with(user)


def test_list_users_delegates_to_user_service(controller, user_service):
    user_service.list_users.return_value = ["user1", "user2"]

    result = controller.list_users()

    assert result == ["user1", "user2"]
    user_service.list_users.assert_called_once_with()


def test_create_user_delegates_to_user_service(controller, user_service):
    payload = {
        "email": "test@test.it",
        "role": "citizen",
    }
    user_service.create_user.return_value = "created_user"

    result = controller.create_user(payload)

    assert result == "created_user"
    user_service.create_user.assert_called_once_with(payload)


def test_update_user_delegates_to_user_service(controller, user_service):
    payload = {
        "role": "admin",
    }
    user_service.update_user.return_value = "updated_user"

    result = controller.update_user(5, payload)

    assert result == "updated_user"
    user_service.update_user.assert_called_once_with(5, payload)


def test_list_notifications_delegates_to_notification_service(
    controller,
    notification_service,
):
    notification_service.list_notifications.return_value = ["notification1"]

    result = controller.list_notifications(user_id=1)

    assert result == ["notification1"]
    notification_service.list_notifications.assert_called_once_with(1)


def test_get_notification_for_user_delegates_to_notification_service(
    controller,
    notification_service,
):
    notification_service.get_user_notification.return_value = "notification"

    result = controller.get_notification_for_user(
        user_id=1,
        notification_id=10,
    )

    assert result == "notification"
    notification_service.get_user_notification.assert_called_once_with(1, 10)


def test_mark_notification_as_read_delegates_to_notification_service(
    controller,
    notification_service,
):
    notification = MagicMock()
    notification_service.mark_as_read.return_value = "read_notification"

    result = controller.mark_notification_as_read(notification)

    assert result == "read_notification"
    notification_service.mark_as_read.assert_called_once_with(notification)