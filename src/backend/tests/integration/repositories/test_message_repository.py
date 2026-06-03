import pytest
from datetime import datetime, timedelta
from participium.models.message import Message
from participium.repositories.message_repository import MessageRepository

pytestmark = pytest.mark.integration

class TestMessageRepositoryIntegration:

    def test_add(self, session):
        repo = MessageRepository(session)
        
        msg = Message(
            body="Ciao, ho una segnalazione da fare.", 
            report_id=1, 
            sender_id=10
        )
        
        result = repo.add(msg)
        session.commit()
        
        assert result.id is not None
        assert result.body == "Ciao, ho una segnalazione da fare."
        assert result.report_id == 1

    def test_list_for_report_filtering_and_ordering(self, session):
        repo = MessageRepository(session)
        
        base_time = datetime.now()
        
        msg_other = Message(body="Altro report", report_id=99, sender_id=1)
        
        msg_new = Message(
            body="Ultimo messaggio", 
            report_id=5, 
            sender_id=1, 
            created_at=base_time + timedelta(minutes=10) 
        )
        msg_old = Message(
            body="Primo messaggio", 
            report_id=5, 
            sender_id=2, 
            created_at=base_time - timedelta(minutes=10)
        )
        msg_mid = Message(
            body="Messaggio di mezzo", 
            report_id=5, 
            sender_id=1, 
            created_at=base_time 
        )
        
        session.add_all([msg_new, msg_other, msg_old, msg_mid])
        session.commit()
        
        results = repo.list_for_report(5)
        
        assert len(results) == 3
        
        assert results[0].body == "Primo messaggio"
        assert results[1].body == "Messaggio di mezzo"
        assert results[2].body == "Ultimo messaggio"

    def test_list_for_report_empty(self, session):
        repo = MessageRepository(session)
        results = repo.list_for_report(999)
        assert results == []    