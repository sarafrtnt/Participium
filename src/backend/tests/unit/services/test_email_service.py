from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from participium.services.email_service import (
    BaseEmailGateway,
    ConsoleEmailGateway,
    SmtpEmailGateway,
    build_email_gateway,
)


class TestBaseEmailGateway:
    def test_send_prints_simulation_message(self, capsys):
        gateway = BaseEmailGateway()

        gateway.send(
            recipient="test@example.com",
            subject="Subject",
            body="Body",
        )

        captured = capsys.readouterr()

        assert "Simulating email send operation." in captured.out


class TestConsoleEmailGateway:
    @patch("participium.services.email_service.uuid4")
    def test_send_writes_email_file(self, mock_uuid, tmp_path):
        mock_uuid.return_value.hex = "test_email_123"
        outbox_dir = tmp_path / "outbox"

        gateway = ConsoleEmailGateway(
            outbox_dir=outbox_dir,
            sender="sender@example.com",
        )

        gateway.send(
            recipient="recipient@example.com",
            subject="Test Subject",
            body="Email body",
        )

        expected_file = outbox_dir / "test_email_123.txt"

        assert expected_file.exists()

        content = expected_file.read_text(encoding="utf-8")

        assert "FROM: sender@example.com" in content
        assert "TO: recipient@example.com" in content
        assert "SUBJECT: Test Subject" in content
        assert "Email body" in content

    def test_init_creates_outbox_directory(self, tmp_path):
        outbox_dir = tmp_path / "nested" / "outbox"

        gateway = ConsoleEmailGateway(
            outbox_dir=outbox_dir,
            sender="sender@example.com",
        )

        assert gateway.outbox_dir == outbox_dir
        assert gateway.sender == "sender@example.com"
        assert outbox_dir.exists()
        assert outbox_dir.is_dir()


class TestSmtpEmailGateway:
    @patch("participium.services.email_service.smtplib.SMTP")
    def test_send_with_tls_and_auth(self, mock_smtp_class):
        smtp_instance = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = smtp_instance

        gateway = SmtpEmailGateway(
            host="smtp.example.com",
            port=587,
            username="user",
            password="password",
            sender="no-reply@example.com",
            use_tls=True,
        )

        gateway.send(
            recipient="recipient@example.com",
            subject="Subject",
            body="Body",
        )

        mock_smtp_class.assert_called_once_with(
            "smtp.example.com",
            587,
            timeout=10,
        )
        smtp_instance.starttls.assert_called_once_with()
        smtp_instance.login.assert_called_once_with("user", "password")
        smtp_instance.send_message.assert_called_once()

        message = smtp_instance.send_message.call_args.args[0]

        assert message["From"] == "no-reply@example.com"
        assert message["To"] == "recipient@example.com"
        assert message["Subject"] == "Subject"
        assert message.get_content().strip() == "Body"

    @patch("participium.services.email_service.smtplib.SMTP")
    def test_send_without_tls_and_without_auth(self, mock_smtp_class):
        smtp_instance = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = smtp_instance

        gateway = SmtpEmailGateway(
            host="smtp.local",
            port=25,
            username=None,
            password=None,
            sender="no-reply@example.com",
            use_tls=False,
        )

        gateway.send(
            recipient="recipient@example.com",
            subject="Subject",
            body="Body",
        )

        mock_smtp_class.assert_called_once_with(
            "smtp.local",
            25,
            timeout=10,
        )
        smtp_instance.starttls.assert_not_called()
        smtp_instance.login.assert_not_called()
        smtp_instance.send_message.assert_called_once()

    @patch("participium.services.email_service.smtplib.SMTP")
    def test_send_does_not_login_with_only_username(self, mock_smtp_class):
        smtp_instance = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = smtp_instance

        gateway = SmtpEmailGateway(
            host="smtp.local",
            port=25,
            username="user",
            password=None,
            sender="no-reply@example.com",
            use_tls=False,
        )

        gateway.send(
            recipient="recipient@example.com",
            subject="Subject",
            body="Body",
        )

        smtp_instance.login.assert_not_called()
        smtp_instance.send_message.assert_called_once()

    @patch("participium.services.email_service.smtplib.SMTP")
    def test_send_does_not_login_with_only_password(self, mock_smtp_class):
        smtp_instance = MagicMock()
        mock_smtp_class.return_value.__enter__.return_value = smtp_instance

        gateway = SmtpEmailGateway(
            host="smtp.local",
            port=25,
            username=None,
            password="password",
            sender="no-reply@example.com",
            use_tls=False,
        )

        gateway.send(
            recipient="recipient@example.com",
            subject="Subject",
            body="Body",
        )

        smtp_instance.login.assert_not_called()
        smtp_instance.send_message.assert_called_once()


class TestBuildEmailGateway:
    def test_returns_smtp_gateway_when_smtp_configured(self):
        settings = SimpleNamespace(
            mail_backend="smtp",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user",
            smtp_password="password",
            mail_from="no-reply@example.com",
            smtp_use_tls=True,
            mail_outbox_dir=Path("/tmp/outbox"),
        )

        gateway = build_email_gateway(settings)

        assert isinstance(gateway, SmtpEmailGateway)
        assert gateway.host == "smtp.example.com"
        assert gateway.port == 587
        assert gateway.username == "user"
        assert gateway.password == "password"
        assert gateway.sender == "no-reply@example.com"
        assert gateway.use_tls is True

    def test_returns_console_gateway_when_backend_is_not_smtp(self, tmp_path):
        settings = SimpleNamespace(
            mail_backend="console",
            smtp_host="smtp.example.com",
            smtp_port=587,
            smtp_username="user",
            smtp_password="password",
            mail_from="no-reply@example.com",
            smtp_use_tls=True,
            mail_outbox_dir=tmp_path / "outbox",
        )

        gateway = build_email_gateway(settings)

        assert isinstance(gateway, ConsoleEmailGateway)
        assert gateway.outbox_dir == tmp_path / "outbox"
        assert gateway.sender == "no-reply@example.com"

    def test_returns_console_gateway_when_smtp_host_missing(self, tmp_path):
        settings = SimpleNamespace(
            mail_backend="smtp",
            smtp_host=None,
            smtp_port=587,
            smtp_username="user",
            smtp_password="password",
            mail_from="no-reply@example.com",
            smtp_use_tls=True,
            mail_outbox_dir=tmp_path / "outbox",
        )

        gateway = build_email_gateway(settings)

        assert isinstance(gateway, ConsoleEmailGateway)
        assert gateway.outbox_dir == tmp_path / "outbox"
        assert gateway.sender == "no-reply@example.com"