import pytest
from participium.models.category import Category
from participium.repositories.category_repository import CategoryRepository


pytestmark = pytest.mark.integration

class TestCategoryRepositoryIntegration:

    def test_add(self, db_session):
        """Verifica che add() inserisca la categoria nella sessione."""
        repo = CategoryRepository(db_session)
        cat = Category(name="Nuova Categoria", is_active=True)
        
        # Act
        result = repo.add(cat)
        db_session.commit() # Salviamo fisicamente sul DB
        
        # Assert
        assert result.id is not None # Se l'id c'è, il DB l'ha salvata
        assert result.name == "Nuova Categoria"

    def test_get_by_id(self, db_session):
        """Verifica il recupero tramite ID primario."""
        repo = CategoryRepository(db_session)
        
        # Setup: Inseriamo a mano un record
        cat = Category(name="Cat ID", is_active=True)
        db_session.add(cat)
        db_session.commit()
        
        # Act & Assert (Trovata)
        found = repo.get_by_id(cat.id)
        assert found is not None
        assert found.name == "Cat ID"
        
        # Act & Assert (Non trovata)
        not_found = repo.get_by_id(9999)
        assert not_found is None

    def test_get_by_name(self, db_session):
        """Verifica la ricerca tramite il campo name."""
        repo = CategoryRepository(db_session)
        
        # Setup
        cat = Category(name="Nome Univoco", is_active=False)
        db_session.add(cat)
        db_session.commit()
        
        # Act & Assert (Trovata)
        found = repo.get_by_name("Nome Univoco")
        assert found is not None
        assert found.id == cat.id
        
        # Act & Assert (Non trovata)
        not_found = repo.get_by_name("Nome Inesistente")
        assert not_found is None

    def test_list_all_ordering_and_filtering(self, db_session):
        """Verifica che list_all() filtri correttamente e ordini per nome A-Z."""
        repo = CategoryRepository(db_session)
        
        # Setup: Inseriamo in ordine non alfabetico
        cat_b = Category(name="B - Inattiva", is_active=False)
        cat_c = Category(name="C - Attiva", is_active=True)
        cat_a = Category(name="A - Attiva", is_active=True)
        
        db_session.add_all([cat_b, cat_c, cat_a])
        db_session.commit()
        
        # Act 1: Tutte le categorie (senza filtro)
        all_cats = repo.list_all(active_only=False)
        
        # Assert 1: Devono essere 3 e ordinate in ordine alfabetico! (A, B, C)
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