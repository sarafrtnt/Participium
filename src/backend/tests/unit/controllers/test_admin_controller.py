from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.controllers.admin_controller import AdminController


@pytest.fixture
def category_service():
    return MagicMock()


@pytest.fixture
def user_service():
    return MagicMock()


@pytest.fixture
def statistics_service():
    return MagicMock()


@pytest.fixture
def controller(category_service, user_service, statistics_service):
    return AdminController(
        category_service=category_service,
        user_service=user_service,
        statistics_service=statistics_service,
    )


def test_list_categories_delegates_to_category_service(controller, category_service):
    category_service.list_categories.return_value = ["cat1", "cat2"]

    result = controller.list_categories(active_only=True)

    assert result == ["cat1", "cat2"]
    category_service.list_categories.assert_called_once_with(active_only=True)


def test_list_categories_default_active_only_false(controller, category_service):
    category_service.list_categories.return_value = ["cat1"]

    result = controller.list_categories()

    assert result == ["cat1"]
    category_service.list_categories.assert_called_once_with(active_only=False)


def test_create_category_delegates_to_category_service(controller, category_service):
    category_service.create_category.return_value = "created-category"

    result = controller.create_category("Nuova Categoria")

    assert result == "created-category"
    category_service.create_category.assert_called_once_with("Nuova Categoria")


def test_update_category_delegates_payload_fields(controller, category_service):
    category_service.update_category.return_value = "updated-category"
    payload = {
        "name": "Updated Name",
        "is_active": False,
    }

    result = controller.update_category(1, payload)

    assert result == "updated-category"
    category_service.update_category.assert_called_once_with(
        1,
        name="Updated Name",
        is_active=False,
    )


def test_update_category_with_missing_payload_fields_passes_none(controller, category_service):
    category_service.update_category.return_value = "updated-category"
    payload = {}

    result = controller.update_category(1, payload)

    assert result == "updated-category"
    category_service.update_category.assert_called_once_with(
        1,
        name=None,
        is_active=None,
    )


def test_list_users_delegates_to_user_service(controller, user_service):
    user_service.list_users.return_value = ["user1", "user2"]

    result = controller.list_users()

    assert result == ["user1", "user2"]
    user_service.list_users.assert_called_once_with()


def test_create_user_delegates_to_user_service(controller, user_service):
    user_service.create_user.return_value = "created-user"
    payload = {
        "username": "testuser",
        "role": "admin",
    }

    result = controller.create_user(payload)

    assert result == "created-user"
    user_service.create_user.assert_called_once_with(payload)


def test_update_user_delegates_to_user_service(controller, user_service):
    user_service.update_user.return_value = "updated-user"
    payload = {
        "role": "operator",
    }

    result = controller.update_user(10, payload)

    assert result == "updated-user"
    user_service.update_user.assert_called_once_with(10, payload)


def test_admin_statistics_delegates_to_statistics_service(controller, statistics_service):
    statistics_service.admin_statistics.return_value = {
        "reports": {
            "total": 10,
        }
    }

    result = controller.admin_statistics()

    assert result == {
        "reports": {
            "total": 10,
        }
    }
    statistics_service.admin_statistics.assert_called_once_with()