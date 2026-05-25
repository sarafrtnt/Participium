import pytest
from datetime import datetime, timedelta
from participium.models.message import Message
from participium.repositories.message_repository import MessageRepository

pytestmark = pytest.mark.integration

class TestMessageRepositoryIntegration:

    def test_add(self, session):
        """Verifica l'inserimento di un messaggio nel database."""
        repo = MessageRepository(session)
        
        # Setup: Creiamo un messaggio fittizio. 
        # (Nota: SQLite di default non impone le Foreign Key, quindi possiamo usare ID inventati)
        msg = Message(
            body="Ciao, ho una segnalazione da fare.", 
            report_id=1, 
            sender_id=10
        )
        
        # Act
        result = repo.add(msg)
        session.commit()
        
        # Assert
        assert result.id is not None
        assert result.body == "Ciao, ho una segnalazione da fare."
        assert result.report_id == 1

    def test_list_for_report_filtering_and_ordering(self, session):
        """Verifica che i messaggi siano filtrati per report e ordinati per data (dal più vecchio)."""
        repo = MessageRepository(session)
        
        base_time = datetime.now()
        
        # Setup: Creiamo messaggi mischiati come tempistiche e appartenenti a Report diversi
        # Messaggio per un ALTRO report (non deve comparire)
        msg_other = Message(body="Altro report", report_id=99, sender_id=1)
        
        # Messaggi per il NOSTRO report (in ordine sparso di creazione)
        msg_new = Message(
            body="Ultimo messaggio", 
            report_id=5, 
            sender_id=1, 
            created_at=base_time + timedelta(minutes=10) # 10 minuti dopo
        )
        msg_old = Message(
            body="Primo messaggio", 
            report_id=5, 
            sender_id=2, 
            created_at=base_time - timedelta(minutes=10) # 10 minuti prima
        )
        msg_mid = Message(
            body="Messaggio di mezzo", 
            report_id=5, 
            sender_id=1, 
            created_at=base_time # Adesso
        )
        
        # Aggiungiamo tutto al DB disordinatamente
        session.add_all([msg_new, msg_other, msg_old, msg_mid])
        session.commit()
        
        # Act: Cerchiamo i messaggi solo per il report_id = 5
        results = repo.list_for_report(5)
        
        # Assert
        # 1. Devono essere esattamente 3 (esclude msg_other)
        assert len(results) == 3
        
        # 2. Devono essere ordinati dal più vecchio al più nuovo (asc)
        assert results[0].body == "Primo messaggio"
        assert results[1].body == "Messaggio di mezzo"
        assert results[2].body == "Ultimo messaggio"

    def test_list_for_report_empty(self, session):
        """I-05-b: list_for_report con report senza messaggi → lista vuota."""
        repo = MessageRepository(session)
        # Il report_id 999 non ha nessun messaggio
        results = repo.list_for_report(999)
        assert results == []    