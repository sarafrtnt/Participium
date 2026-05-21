from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from werkzeug.datastructures import FileStorage

from participium.services.storage_service import (
    LocalFileStorageService,
    StorageService,
)


@pytest.fixture
def uploaded_file():
    file = MagicMock(spec=FileStorage)
    file.filename = "test_immagine.jpg"
    return file


@pytest.fixture
def media_root(tmp_path):
    return tmp_path / "media"


@pytest.fixture
def storage_service(media_root):
    return LocalFileStorageService(media_root)


class TestStorageService:
    def test_save_returns_simulated_file(self, capsys):
        service = StorageService()
        uploaded_file = MagicMock(spec=FileStorage)

        result = service.save(uploaded_file)

        captured = capsys.readouterr()

        assert result == "simulated-file"
        assert "Simulating file storage operation." in captured.out


class TestLocalFileStorageService:
    def test_init_creates_media_root_directory(self, tmp_path):
        media_root = tmp_path / "nested" / "media"

        service = LocalFileStorageService(media_root)

        assert service.media_root == media_root
        assert media_root.exists()
        assert media_root.is_dir()

    @patch("participium.services.storage_service.uuid4")
    def test_save_stores_file_with_generated_safe_name(
        self,
        mock_uuid,
        storage_service,
        uploaded_file,
        media_root,
    ):
        mock_uuid.return_value.hex = "abc123"

        result = storage_service.save(uploaded_file)

        expected_name = "abc123_test_immagine.jpg"
        expected_path = media_root / expected_name

        assert result == expected_name
        uploaded_file.save.assert_called_once_with(expected_path)

    @patch("participium.services.storage_service.uuid4")
    def test_save_uses_default_filename_when_filename_is_none(
        self,
        mock_uuid,
        storage_service,
        uploaded_file,
        media_root,
    ):
        mock_uuid.return_value.hex = "000"
        uploaded_file.filename = None

        result = storage_service.save(uploaded_file)

        expected_name = "000_attachment.bin"
        expected_path = media_root / expected_name

        assert result == expected_name
        uploaded_file.save.assert_called_once_with(expected_path)

    @patch("participium.services.storage_service.uuid4")
    def test_save_uses_default_filename_when_filename_is_empty(
        self,
        mock_uuid,
        storage_service,
        uploaded_file,
        media_root,
    ):
        mock_uuid.return_value.hex = "111"
        uploaded_file.filename = ""

        result = storage_service.save(uploaded_file)

        expected_name = "111_attachment.bin"
        expected_path = media_root / expected_name

        assert result == expected_name
        uploaded_file.save.assert_called_once_with(expected_path)

    @patch("participium.services.storage_service.uuid4")
    def test_save_sanitizes_filename(
        self,
        mock_uuid,
        storage_service,
        uploaded_file,
        media_root,
    ):
        mock_uuid.return_value.hex = "xyz"
        uploaded_file.filename = "nome con spazi.png"

        result = storage_service.save(uploaded_file)

        expected_name = "xyz_nome_con_spazi.png"
        expected_path = media_root / expected_name

        assert result == expected_name
        uploaded_file.save.assert_called_once_with(expected_path)

    @patch("participium.services.storage_service.uuid4")
    def test_save_sanitizes_unsafe_filename(
        self,
        mock_uuid,
        storage_service,
        uploaded_file,
        media_root,
    ):
        mock_uuid.return_value.hex = "safe"
        uploaded_file.filename = "../../../evil file.png"

        result = storage_service.save(uploaded_file)

        expected_name = "safe_evil_file.png"
        expected_path = media_root / expected_name

        assert result == expected_name
        uploaded_file.save.assert_called_once_with(expected_path)