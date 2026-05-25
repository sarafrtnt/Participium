from __future__ import annotations

from participium.app import create_app
from participium.config import Settings


def make_settings(tmp_path, **overrides) -> Settings:
    data = {
        "app_name": "participium-test",
        "secret_key": "test-secret-key",
        "debug": False,
        "frontend_origin": "http://localhost:5173",
        "host": "127.0.0.1",
        "port": 5050,

        "auto_init_db": False,
        "bootstrap_reference_data": False,
        "bootstrap_demo_data": False,

        "mail_backend": "console",
        "mail_from": "noreply@test.local",
        "mail_outbox_dir": tmp_path / "outbox",

        "smtp_host": None,
        "smtp_port": 587,
        "smtp_username": None,
        "smtp_password": None,
        "smtp_use_tls": False,

        "expose_verification_links": True,

        "media_root": tmp_path / "uploads",

        "max_content_length": 16 * 1024 * 1024,

        "instance_path": tmp_path / "instance",
    }

    data.update(overrides)

    return Settings(**data)


class TestCreateApp:

    def test_auto_init_db_disabled(self, tmp_path):
        settings = make_settings(
            tmp_path,
            auto_init_db=False,
        )

        app = create_app(settings)

        assert app is not None

    def test_auto_init_db_enabled_without_seed(self, tmp_path):
        settings = make_settings(
            tmp_path,
            auto_init_db=True,
            bootstrap_reference_data=False,
            bootstrap_demo_data=False,
        )

        app = create_app(settings)

        assert app is not None

    def test_auto_init_db_with_reference_seed(self, tmp_path):
        settings = make_settings(
            tmp_path,
            auto_init_db=True,
            bootstrap_reference_data=True,
            bootstrap_demo_data=False,
        )

        app = create_app(settings)

        assert app is not None

    def test_auto_init_db_with_demo_seed(self, tmp_path):
        settings = make_settings(
            tmp_path,
            auto_init_db=True,
            bootstrap_reference_data=True,
            bootstrap_demo_data=True,
        )

        app = create_app(settings)

        assert app is not None