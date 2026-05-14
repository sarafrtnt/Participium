from __future__ import annotations

import pytest

from participium.core.exceptions import ValidationError
from participium.models.category import Category
from participium.repositories.category_repository import CategoryRepository
from participium.services.category_service import CategoryService


@pytest.mark.integration
def test_create_category_persists_to_database(db_session):
    repository = CategoryRepository(db_session)

    service = CategoryService(
        db_session,
        repository,
    )

    created = service.create_category("Roads")

    db_category = db_session.get(Category, created.id)

    assert db_category is not None
    assert db_category.name == "Roads"
    assert db_category.is_active is True


@pytest.mark.integration
def test_create_category_duplicate_raises_validation_error(db_session):
    repository = CategoryRepository(db_session)

    service = CategoryService(
        db_session,
        repository,
    )

    service.create_category("Roads")

    with pytest.raises(
        ValidationError,
        match="Category name already exists.",
    ):
        service.create_category("Roads")

    categories = db_session.query(Category).all()

    assert len(categories) == 1