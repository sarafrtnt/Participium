import pytest
from datetime import datetime, timedelta

from participium.models.notification import Notification
from participium.models.enums import NotificationType
from participium.repositories.notification_repository import NotificationRepository

pytestmark = pytest.mark.integration

class TestNotificationRepositoryIntegration:

    def test_add_and_get_by_id(self, db_session):
        """Verifica l'inserimento e il recupero singolo."""
        repo = NotificationRepository(db_session)
        notif = Notification(
            user_id=1, 
            type=NotificationType.SYSTEM, 
            title="Nuova registrazione", # Aggiunto title!
            body="Benvenuto!",           # Usiamo body invece di message
            is_read=False
        )
        
        # Act
        result = repo.add(notif)
        db_session.commit()
        
        # Assert
        assert result.id is not None
        
        fetched = repo.get_by_id(result.id)
        assert fetched is not None
        assert fetched.body == "Benvenuto!"
        assert fetched.title == "Nuova registrazione"
        
        # Test ID inesistente
        assert repo.get_by_id(9999) is None

    def test_list_for_user_ordering(self, db_session):
        """Verifica che le notifiche siano filtrate per utente e in ordine DESC (più recenti prima)."""
        repo = NotificationRepository(db_session)
        base_time = datetime.now()
        
        # Setup
        n_other = Notification(user_id=2, type=NotificationType.SYSTEM, title="T", body="Altro utente", created_at=base_time)
        n_old = Notification(user_id=1, type=NotificationType.SYSTEM, title="T", body="Vecchia", created_at=base_time - timedelta(days=1))
        n_new = Notification(user_id=1, type=NotificationType.SYSTEM, title="T", body="Nuova", created_at=base_time + timedelta(days=1))
        n_mid = Notification(user_id=1, type=NotificationType.SYSTEM, title="T", body="Media", created_at=base_time)
        
        db_session.add_all([n_other, n_old, n_new, n_mid])
        db_session.commit()
        
        # Act
        results = repo.list_for_user(1)
        
        # Assert
        assert len(results) == 3
        # L'ordine DEVE essere: Nuova (futuro), Media (oggi), Vecchia (ieri)
        assert results[0].body == "Nuova"
        assert results[1].body == "Media"
        assert results[2].body == "Vecchia"

    def test_list_unread_message_notifications(self, db_session):
        """Verifica il filtro complesso: utente corretto, tipo MESSAGE, non lette, e filtro report opzionale."""
        repo = NotificationRepository(db_session)
        
        # Setup
        n1 = Notification(user_id=1, type=NotificationType.MESSAGE, is_read=False, report_id=10, title="Msg", body="Unread msg R10")
        n2 = Notification(user_id=1, type=NotificationType.MESSAGE, is_read=True, report_id=10, title="Msg", body="Read msg R10")
        n3 = Notification(user_id=1, type=NotificationType.STATUS_CHANGE, is_read=False, report_id=10, title="Status", body="Unread status")
        n4 = Notification(user_id=1, type=NotificationType.MESSAGE, is_read=False, report_id=20, title="Msg", body="Unread msg R20")
        
        db_session.add_all([n1, n2, n3, n4])
        db_session.commit()
        
        # Act 1
        unread_all = repo.list_unread_message_notifications(user_id=1)
        assert len(unread_all) == 2
        bodies = [n.body for n in unread_all]
        assert "Unread msg R10" in bodies
        assert "Unread msg R20" in bodies
        
        # Act 2
        unread_r10 = repo.list_unread_message_notifications(user_id=1, report_id=10)
        assert len(unread_r10) == 1
        assert unread_r10[0].body == "Unread msg R10"

    def test_delete_for_user(self, db_session):
        """Verifica che la cancellazione colpisca solo le notifiche dell'utente richiesto."""
        repo = NotificationRepository(db_session)
        
        db_session.add(Notification(user_id=1, type=NotificationType.SYSTEM, title="T", body="Cancella questa"))
        db_session.add(Notification(user_id=2, type=NotificationType.SYSTEM, title="T", body="Tieni questa"))
        db_session.commit()
        
        # Act
        repo.delete_for_user(user_id=1)
        db_session.commit()
        
        # Assert
        assert len(repo.list_for_user(1)) == 0
        assert len(repo.list_for_user(2)) == 1