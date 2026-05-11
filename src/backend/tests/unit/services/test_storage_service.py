import pytest
from unittest.mock import MagicMock, patch
from pathlib import Path
from werkzeug.datastructures import FileStorage
from participium.services.storage_service import StorageService, LocalFileStorageService


@pytest.fixture
def mock_file():
    """Simula un file caricato tramite form."""
    file = MagicMock(spec=FileStorage)
    file.filename = "test_immagine.jpg"
    return file

@pytest.fixture
def media_root(tmp_path):
    """Cartella temporanea isolata."""
    return tmp_path / "media"

@pytest.fixture
def storage_service(media_root):
    return LocalFileStorageService(media_root)



class TestLocalFileStorageSave:
    
    @patch("participium.services.storage_service.uuid4")
    def test_save_success_flow(self, mock_uuid, storage_service, mock_file, media_root):
        """Verifica il percorso felice: generazione nome e salvataggio fisico."""
        # Setup: forziamo l'UUID per avere un risultato prevedibile
        mock_uuid.return_value.hex = "abc123"
        
        # Esecuzione
        result_name = storage_service.save(mock_file)
        
        # Verifiche (White Box)
        expected_name = "abc123_test_immagine.jpg"
        assert result_name == expected_name
        
        # Verifichiamo che la cartella sia stata creata (logica dell'__init__)
        assert media_root.exists()
        
        # Verifichiamo che sia stato chiamato il metodo .save() del file di Werkzeug
        expected_path = media_root / expected_name
        mock_file.save.assert_called_once_with(expected_path)

    @patch("participium.services.storage_service.uuid4")
    def test_save_with_none_filename(self, mock_uuid, storage_service, mock_file, media_root):
        """Copre il ramo 'or attachment.bin' quando il filename è mancante."""
        mock_uuid.return_value.hex = "000"
        mock_file.filename = None # Forziamo il caso None
        
        result_name = storage_service.save(mock_file)
        
        assert result_name == "000_attachment.bin"
        mock_file.save.assert_called_once()

    def test_save_secure_filename_conversion(self, storage_service, mock_file):
        """Verifica che gli spazi nel nome file vengano convertiti (White Box: secure_filename)."""
        mock_file.filename = "nome con spazi.png"
        
        result_name = storage_service.save(mock_file)
        
        # Verifichiamo che lo spazio sia diventato underscore (comportamento di secure_filename)
        assert "nome_con_spazi.png" in result_name

   
class TestBaseStorageService:
    def test_base_save_method(self):
        """Testa il metodo della classe base per arrivare al 100% di coverage."""
        base_service = StorageService()
        mock_file = MagicMock(spec=FileStorage)
        
        result = base_service.save(mock_file)
        
        assert result == "simulated-file"    