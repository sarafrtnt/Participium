from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from participium.core.exceptions import NotFoundError, ValidationError
from participium.models.category import Category
from participium.services.category_service import CategoryService


@pytest.fixture
def session():
    return MagicMock()


@pytest.fixture
def repository():
    return MagicMock()


@pytest.fixture
def service(session, repository):
    return CategoryService(
        session=session,
        category_repository=repository,
    )


class TestListCategories:
    def test_list_categories_uses_default_active_only_false(self, service, repository):
        expected = [
            Category(name="Roads", is_active=True),
        ]
        repository.list_all.return_value = expected

        result = service.list_categories()

        assert result == expected
        repository.list_all.assert_called_once_with(active_only=False)

    def test_list_categories_with_active_only_true(self, service, repository):
        expected = [
            Category(name="Roads", is_active=True),
        ]
        repository.list_all.return_value = expected

        result = service.list_categories(active_only=True)

        assert result == expected
        repository.list_all.assert_called_once_with(active_only=True)


class TestGetCategory:
    def test_get_category_returns_category(self, service, repository):
        category = Category(name="Lighting", is_active=True)
        repository.get_by_id.return_value = category

        result = service.get_category(1)

        assert result == category
        repository.get_by_id.assert_called_once_with(1)

    def test_get_category_raises_not_found(self, service, repository):
        repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="Category not found."):
            service.get_category(999)

        repository.get_by_id.assert_called_once_with(999)


class TestCreateCategory:
    def test_create_category_success(self, service, repository, session):
        created_category = Category(name="Transport", is_active=True)

        repository.get_by_name.return_value = None
        repository.add.return_value = created_category

        result = service.create_category("  Transport  ")

        assert result == created_category

        repository.get_by_name.assert_called_once_with("Transport")
        repository.add.assert_called_once()

        added_category = repository.add.call_args.args[0]

        assert isinstance(added_category, Category)
        assert added_category.name == "Transport"
        assert added_category.is_active is True

        session.commit.assert_called_once_with()

    @pytest.mark.parametrize(
        "invalid_name",
        [
            "",
            "   ",
            "\n",
            "\t",
        ],
    )
    def test_create_category_rejects_empty_name(
        self,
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
        self,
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


class TestUpdateCategory:
    def test_update_category_raises_not_found(self, service, repository, session):
        repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError, match="Category not found."):
            service.update_category(999, name="New Name")

        repository.get_by_id.assert_called_once_with(999)
        repository.get_by_name.assert_not_called()
        session.commit.assert_not_called()

    def test_update_category_updates_name(self, service, repository, session):
        category = Category(name="Old", is_active=True)
        category.id = 1

        repository.get_by_id.return_value = category
        repository.get_by_name.return_value = None

        result = service.update_category(
            1,
            name="  New Name  ",
        )

        assert result == category
        assert category.name == "New Name"

        repository.get_by_id.assert_called_once_with(1)
        repository.get_by_name.assert_called_once_with("New Name")
        session.commit.assert_called_once_with()

    def test_update_category_updates_active_flag(self, service, repository, session):
        category = Category(name="Roads", is_active=True)
        category.id = 1

        repository.get_by_id.return_value = category

        result = service.update_category(
            1,
            is_active=False,
        )

        assert result == category
        assert category.is_active is False

        repository.get_by_id.assert_called_once_with(1)
        repository.get_by_name.assert_not_called()
        session.commit.assert_called_once_with()

    def test_update_category_updates_name_and_active_flag(
        self,
        service,
        repository,
        session,
    ):
        category = Category(name="Old", is_active=True)
        category.id = 1

        repository.get_by_id.return_value = category
        repository.get_by_name.return_value = None

        result = service.update_category(
            1,
            name="New Name",
            is_active=False,
        )

        assert result == category
        assert category.name == "New Name"
        assert category.is_active is False

        repository.get_by_id.assert_called_once_with(1)
        repository.get_by_name.assert_called_once_with("New Name")
        session.commit.assert_called_once_with()

    def test_update_category_rejects_duplicate_name(
        self,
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
            service.update_category(
                1,
                name="Lighting",
            )

        assert category.name == "Roads"
        session.commit.assert_not_called()

    def test_update_category_allows_same_name(self, service, repository, session):
        category = Category(name="Roads", is_active=True)
        category.id = 1

        repository.get_by_id.return_value = category
        repository.get_by_name.return_value = category

        result = service.update_category(
            1,
            name="Roads",
        )

        assert result == category
        assert category.name == "Roads"
        session.commit.assert_called_once_with()

    def test_update_category_empty_name_is_ignored(self, service, repository, session):
        category = Category(name="Roads", is_active=True)
        category.id = 1

        repository.get_by_id.return_value = category

        result = service.update_category(
            1,
            name="",
        )

        assert result == category
        assert category.name == "Roads"

        repository.get_by_id.assert_called_once_with(1)
        repository.get_by_name.assert_not_called()
        session.commit.assert_called_once_with()