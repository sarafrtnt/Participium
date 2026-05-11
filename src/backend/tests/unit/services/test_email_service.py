import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path

# NOTA: Assicurati che il nome del file da cui importi sia corretto. 
# Se il tuo file si chiama in modo diverso (es. email.py), cambia "email_service".
from participium.services.email_service import (
    BaseEmailGateway,
    ConsoleEmailGateway,
    SmtpEmailGateway,
    build_email_gateway
)


# TEST: BaseEmailGateway
class TestBaseEmailGateway:
    def test_send_base_gateway(self, capsys):
        """Verifica che la classe base stampi semplicemente a video senza fare nulla di reale."""
        gateway = BaseEmailGateway()
        gateway.send("test@example.com", "Oggetto", "Corpo")
        
        # capsys è una fixture nativa di pytest per catturare i print() nel terminale
        captured = capsys.readouterr()
        assert "Simulating email send operation." in captured.out



# TEST: ConsoleEmailGateway
class TestConsoleEmailGateway:
    
    @patch("participium.services.email_service.uuid4")
    def test_send_console_gateway(self, mock_uuid, tmp_path):
        """Verifica la creazione del file fisico della mail nella cartella temporanea."""
        # Fissiamo l'UUID finto per sapere come si chiamerà il file
        mock_uuid.return_value.hex = "test_email_123"
        outbox = tmp_path / "outbox"
        
        gateway = ConsoleEmailGateway(outbox_dir=outbox, sender="mittente@test.it")
        gateway.send("dest@test.it", "Oggetto Test", "Testo del messaggio")
        
        # Verifichiamo che il file sia stato effettivamente creato su disco
        expected_file = outbox / "test_email_123.txt"
        assert expected_file.exists()
        
        # Verifichiamo che il contenuto del file sia formattato correttamente
        content = expected_file.read_text(encoding="utf-8")
        assert "FROM: mittente@test.it" in content
        assert "TO: dest@test.it" in content
        assert "SUBJECT: Oggetto Test" in content
        assert "Testo del messaggio" in content



# TEST: SmtpEmailGateway
class TestSmtpEmailGateway:

    @patch("participium.services.email_service.smtplib.SMTP")
    def test_send_smtp_with_tls_and_auth(self, mock_smtp_class):
        """Testa il ramo completo (Tutti gli IF sono True: TLS attivo e Credenziali presenti)."""
        # Creiamo un finto server SMTP per il context manager (il blocco 'with smtplib.SMTP(...) as smtp:')
        mock_smtp_instance = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp_instance
        
        gateway = SmtpEmailGateway(
            host="smtp.test.com", port=587,
            username="user123", password="password123",
            sender="no-reply@test.com", use_tls=True
        )
        
        gateway.send("dest@test.com", "Oggetto", "Corpo test")
        
        # Verifichiamo che i metodi corretti della libreria smtplib siano stati chiamati
        mock_smtp_class.assert_called_once_with("smtp.test.com", 587, timeout=10)
        mock_smtp_instance.starttls.assert_called_once()
        mock_smtp_instance.login.assert_called_once_with("user123", "password123")
        mock_smtp_instance.send_message.assert_called_once()

    @patch("participium.services.email_service.smtplib.SMTP")
    def test_send_smtp_no_tls_no_auth(self, mock_smtp_class):
        """Testa i rami corti (Gli IF sono False: niente TLS e niente credenziali)."""
        mock_smtp_instance = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = mock_smtp_instance
        
        gateway = SmtpEmailGateway(
            host="smtp.local", port=25,
            username=None, password=None,
            sender="no-reply@test.com", use_tls=False
        )
        
        gateway.send("dest@test.com", "Oggetto", "Corpo test")
        
        # Verifica che NON abbia provato a fare starttls o login
        mock_smtp_instance.starttls.assert_not_called()
        mock_smtp_instance.login.assert_not_called()
        # Ma deve comunque aver inviato il messaggio
        mock_smtp_instance.send_message.assert_called_once()


# TEST: build_email_gateway
class TestBuildEmailGateway:

    def test_build_smtp_gateway_success(self):
        """Verifica la factory quando c'è SMTP e l'host è configurato (Ramo AND tutto True)."""
        settings = MagicMock(
            mail_backend="smtp", smtp_host="smtp.test", smtp_port=25,
            smtp_username="u", smtp_password="p", mail_from="f@test", smtp_use_tls=False
        )
        gateway = build_email_gateway(settings)
        assert isinstance(gateway, SmtpEmailGateway)

    def test_build_console_gateway_wrong_backend(self):
        """Verifica la factory se backend non è smtp (Ramo AND si ferma a False subito)."""
        settings_console = MagicMock(mail_backend="console", mail_outbox_dir=Path("/tmp"), mail_from="f@test")
        gateway = build_email_gateway(settings_console)
        assert isinstance(gateway, ConsoleEmailGateway)
        
    def test_build_console_gateway_missing_host(self):
        """Verifica la factory se backend è smtp ma Manca l'host (Ramo AND secondo elemento False)."""
        settings_missing_host = MagicMock(
            mail_backend="smtp", smtp_host=None,  # <-- Nessun host!
            mail_outbox_dir=Path("/tmp"), mail_from="f@test"
        )
        gateway = build_email_gateway(settings_missing_host)
        assert isinstance(gateway, ConsoleEmailGateway)