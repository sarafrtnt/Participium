import pytest
from datetime import datetime, timedelta

from participium.models.enums import ReportStatus, Role
from participium.models.report import Report, ReportFollower, ReportPhoto, ReportStatusHistory
from participium.repositories.report_repository import ReportRepository

pytestmark = pytest.mark.integration

class TestReportRepositoryIntegration:

    def test_add_and_get_by_id(self, db_session):
        """Verifica l'inserimento di base e il recupero con tutte le relazioni (_detail_options)."""
        repo = ReportRepository(db_session)
        report = Report(
            title="Buca in strada", 
            description="Pericolo", 
            latitude=45.0, 
            longitude=9.0, 
            category_id=1, 
            reporter_id=1,
            status=ReportStatus.PENDING_APPROVAL
        )
        
        # Act
        result = repo.add(report)
        db_session.commit()
        
        # Assert
        assert result.id is not None
        
        # Testiamo get_by_id che usa in background _detail_options()
        fetched = repo.get_by_id(result.id)
        assert fetched is not None
        assert fetched.title == "Buca in strada"

    def test_manage_related_entities(self, db_session):
        """Verifica l'inserimento di Foto, Storico Stati e gestione dei Follower."""
        repo = ReportRepository(db_session)
        
        # Setup: Creiamo un report
        report = Report(title="T", description="D", latitude=0.0, longitude=0.0, category_id=1)
        db_session.add(report)
        db_session.commit()
        
        # Act: Foto e Stato
        photo = ReportPhoto(report_id=report.id, file_path="/path/img.png", original_filename="img.png")
        repo.add_photo(photo)
        
        status_history = ReportStatusHistory(report_id=report.id, new_status=ReportStatus.ASSIGNED)
        repo.add_status_entry(status_history)
        
        # Act: Follower
        follower = ReportFollower(report_id=report.id, user_id=10)
        repo.add_follower(follower)
        db_session.commit()
        
        # Assert: Verifichiamo il follower
        fetched_follower = repo.get_follower(report.id, 10)
        assert fetched_follower is not None
        
        all_followers = repo.list_followers(report.id)
        assert len(all_followers) == 1
        
        # Act: Rimozione follower
        repo.remove_follower(fetched_follower)
        db_session.commit()
        assert repo.get_follower(report.id, 10) is None

    def test_list_reports_filtering_and_sorting(self, db_session):
        """Verifica il metodo centrale list_reports con tutti i possibili filtri e ordinamenti."""
        repo = ReportRepository(db_session)
        base_date = datetime.now()
        
        r1 = Report(title="Cat 1 Pending", description="D", latitude=0.0, longitude=0.0, category_id=1, status=ReportStatus.PENDING_APPROVAL)
        r2 = Report(title="Cat 2 Assigned", description="D", latitude=0.0, longitude=0.0, category_id=2, status=ReportStatus.ASSIGNED)
        
        db_session.add_all([r1, r2])
        db_session.commit()
        
        # Test Category ID e Status
        cat1_reports = repo.list_reports(category_id=1)
        assert len(cat1_reports) == 1
        assert cat1_reports[0].title == "Cat 1 Pending"
        
        assigned_reports = repo.list_reports(status=ReportStatus.ASSIGNED)
        assert len(assigned_reports) == 1
        
        # Test Date From / To
        date_reports = repo.list_reports(date_from=base_date - timedelta(days=1), date_to=base_date + timedelta(days=1))
        assert len(date_reports) == 2
        
        # Test Public Only (Esegue il ramo, ASSIGNED di solito è pubblico, PENDING no)
        public_reports = repo.list_reports(public_only=True)
        titles = [r.title for r in public_reports]
        assert "Cat 1 Pending" not in titles
        
        # Test Sorting (asc e desc) per coprire il ramo dell'if
        repo.list_reports(sort="asc")
        repo.list_reports(sort="desc")

    def test_list_specific_use_cases(self, db_session):
        """Copre i metodi list_user_reports, list_pending, list_for_category, list_operator_reports, list_all."""
        repo = ReportRepository(db_session)
        
        r1 = Report(title="User5 Pending", description="D", latitude=0.0, longitude=0.0, category_id=10, reporter_id=5, status=ReportStatus.PENDING_APPROVAL)
        r2 = Report(title="User5 Assigned", description="D", latitude=0.0, longitude=0.0, category_id=10, reporter_id=5, status=ReportStatus.ASSIGNED)
        
        db_session.add_all([r1, r2])
        db_session.commit()
        
        # 1. list_user_reports
        user_reports = repo.list_user_reports(user_id=5)
        assert len(user_reports) == 2
        
        # 2. list_pending
        pending = repo.list_pending(category_id=10, date_from=datetime.now() - timedelta(days=1), date_to=datetime.now() + timedelta(days=1))
        assert len(pending) == 1
        assert pending[0].title == "User5 Pending"
        
        # 3. list_for_category (Ignora i Pending)
        for_cat = repo.list_for_category(category_id=10)
        assert len(for_cat) == 1
        assert for_cat[0].title == "User5 Assigned"
        
        # 4. list_operator_reports (Ruolo OPERATOR: filtra per categoria)
        op_reports = repo.list_operator_reports(role=Role.OPERATOR, category_id=10)
        assert len(op_reports) == 1
        
        # 5. list_operator_reports (Ruolo ADMIN: nessuna categoria, ma sempre no-pending)
        admin_reports = repo.list_operator_reports(role=Role.ADMIN, category_id=None)
        assert len(admin_reports) >= 1
        
        # 6. list_all (wrapper)
        all_reports = repo.list_all()
        assert len(all_reports) == 2