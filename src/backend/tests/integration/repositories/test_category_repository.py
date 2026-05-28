import pytest
from participium.models.category import Category
from participium.repositories.category_repository import CategoryRepository


pytestmark = pytest.mark.integration

class TestCategoryRepositoryIntegration:

    def test_add(self, session):
        repo = CategoryRepository(session)
        cat = Category(name="Nuova Categoria", is_active=True)
        
        result = repo.add(cat)
        session.commit() 
        
        assert result.id is not None 
        assert result.name == "Nuova Categoria"

    def test_get_by_id(self, session):
        repo = CategoryRepository(session)
        
        cat = Category(name="Cat ID", is_active=True)
        session.add(cat)
        session.commit()
        
        found = repo.get_by_id(cat.id)
        assert found is not None
        assert found.name == "Cat ID"
        
        not_found = repo.get_by_id(9999)
        assert not_found is None

    def test_get_by_name(self, session):
        repo = CategoryRepository(session)
        
        cat = Category(name="Nome Univoco", is_active=False)
        session.add(cat)
        session.commit()
        
        found = repo.get_by_name("Nome Univoco")
        assert found is not None
        assert found.id == cat.id
        
        not_found = repo.get_by_name("Nome Inesistente")
        assert not_found is None

    def test_list_all_ordering_and_filtering(self, session):
        repo = CategoryRepository(session)
        
        cat_b = Category(name="B - Inattiva", is_active=False)
        cat_c = Category(name="C - Attiva", is_active=True)
        cat_a = Category(name="A - Attiva", is_active=True)
        
        session.add_all([cat_b, cat_c, cat_a])
        session.commit()
        
        all_cats = repo.list_all(active_only=False)
        
        assert len(all_cats) == 3
        assert all_cats[0].name == "A - Attiva"
        assert all_cats[1].name == "B - Inattiva"
        assert all_cats[2].name == "C - Attiva"
        
        # Act 2: Solo quelle attive
        active_cats = repo.list_all(active_only=True)
        
        # Assert 2: Devono essere 2, ignorando la B
        assert len(active_cats) == 2
        assert active_cats[0].name == "A - Attiva"
        assert active_cats[1].name == "C - Attiva"