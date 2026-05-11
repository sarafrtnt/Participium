from __future__ import annotations

from unittest.mock import Mock

import pytest

from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.category import Category
from participium.services.category_service import CategoryService


@pytest.fixture
def session():
    return Mock()


@pytest.fixture
def repository():
    return Mock()


@pytest.fixture
def service(session, repository):
    return CategoryService(session, repository)


def test_list_categories_calls_repository(service, repository):
    expected = [Category(name="Roads", is_active=True)]

    repository.list_all.return_value = expected

    result = service.list_categories(active_only=True)

    repository.list_all.assert_called_once_with(active_only=True)
    assert result == expected


def test_get_category_returns_category(service, repository):
    category = Category(name="Lighting", is_active=True)

    repository.get_by_id.return_value = category

    result = service.get_category(1)

    repository.get_by_id.assert_called_once_with(1)
    assert result == category


def test_get_category_raises_not_found(service, repository):
    repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError, match="Category not found."):
        service.get_category(999)


def test_create_category_success(service, repository, session):
    created = Category(name="Transport", is_active=True)

    repository.get_by_name.return_value = None
    repository.add.return_value = created

    result = service.create_category("  Transport  ")

    repository.get_by_name.assert_called_once_with("Transport")
    repository.add.assert_called_once()

    added_category = repository.add.call_args[0][0]

    assert added_category.name == "Transport"
    assert added_category.is_active is True

    session.commit.assert_called_once()

    assert result == created


@pytest.mark.parametrize(
    "invalid_name",
    [
        "",
        "   ",
        "\n",
        "\t",
    ],
)
def test_create_category_rejects_empty_names(
    service,
    repository,
    session,
    invalid_name,
):
    with pytest.raises(ValidationError, match="Category name is required."):
        service.create_category(invalid_name)

    repository.get_by_name.assert_not_called()
    repository.add.assert_not_called()
    session.commit.assert_not_called()


def test_create_category_rejects_duplicate_name(
    service,
    repository,
    session,
):
    repository.get_by_name.return_value = Category(
        name="Transport",
        is_active=True,
    )

    with pytest.raises(ValidationError, match="Category name already exists."):
        service.create_category("Transport")

    repository.add.assert_not_called()
    session.commit.assert_not_called()


def test_update_category_updates_name(service, repository, session):
    category = Category(name="Old", is_active=True)
    category.id = 1

    repository.get_by_id.return_value = category
    repository.get_by_name.return_value = None

    result = service.update_category(1, name="  New Name  ")

    assert category.name == "New Name"

    session.commit.assert_called_once()

    assert result == category


def test_update_category_updates_active_flag(service, repository, session):
    category = Category(name="Roads", is_active=True)

    repository.get_by_id.return_value = category

    service.update_category(1, is_active=False)

    assert category.is_active is False

    session.commit.assert_called_once()


def test_update_category_rejects_duplicate_name(
    service,
    repository,
    session,
):
    category = Category(name="Roads", is_active=True)
    category.id = 1

    duplicate = Category(name="Lighting", is_active=True)
    duplicate.id = 2

    repository.get_by_id.return_value = category
    repository.get_by_name.return_value = duplicate

    with pytest.raises(ValidationError, match="Category name already exists."):
        service.update_category(1, name="Lighting")

    session.commit.assert_not_called()


def test_update_category_allows_same_name(
    service,
    repository,
    session,
):
    category = Category(name="Roads", is_active=True)
    category.id = 1

    repository.get_by_id.return_value = category
    repository.get_by_name.return_value = category

    service.update_category(1, name="Roads")

    session.commit.assert_called_once()