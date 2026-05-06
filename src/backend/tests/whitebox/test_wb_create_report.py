from __future__ import annotations

from unittest.mock import Mock, ANY, call

import pytest

from participium.models.report import Report, ReportPhoto, ReportStatusHistory, ReportStatus
from participium.core.exceptions import ValidationError
from participium.services.report_service import ReportService


pytestmark = pytest.mark.whitebox


def _user(*, user_id: int) -> Mock:
    user = Mock()
    user.id = user_id
    return user

def _category(*, category_id: int, is_active: bool = True) -> Mock:
    category = Mock()
    category.id = category_id
    category.is_active = is_active
    return category

def _photo(*, filename: str | None, content_type: str = "image/jpeg") -> Mock:
    photo = Mock()
    photo.filename = filename
    photo.content_type = content_type
    return photo

@pytest.fixture
def report_service_bundle() -> dict[str, object]:
    session = Mock()
    category_repository = Mock()
    report_repository = Mock()
    storage_service = Mock()
    
    service = ReportService(
        session=session,
        category_repository=category_repository,
        report_repository=report_repository,
        storage_service=storage_service,
    )
    # Mock del metodo chiamato all'ultima riga di create_report
    service.get_report = Mock(return_value="returned_report_instance")

    return {
        "service": service,
        "session": session,
        "category_repository": category_repository,
        "report_repository": report_repository,
        "storage_service": storage_service,
        "reporter": _user(user_id=10),
    }

@pytest.fixture
def validation_case(report_service_bundle: dict[str, object]) -> dict[str, object]:
    """Fixture base per i test di validazione (fornisce una categoria valida per superare il primo if)."""
    category = _category(category_id=5, is_active=True)
    report_service_bundle["category_repository"].get_by_id.return_value = category
    return report_service_bundle

@pytest.fixture
def valid_single_photo_case(validation_case: dict[str, object]) -> dict[str, object]:
    """Prepara lo stato per un salvataggio con successo di una singola foto."""
    photo = _photo(filename="buca_stradale.jpg")
    validation_case["photos"] = [photo]
    validation_case["storage_service"].save.return_value = "/storage/buca_stradale.jpg"
    return validation_case

@pytest.fixture
def valid_multiple_photos_case(validation_case: dict[str, object]) -> dict[str, object]:
    """Prepara lo stato per un salvataggio con successo di foto multiple, inclusa una da scartare."""
    photos = [
        _photo(filename="foto1.jpg"),
        _photo(filename=None), # Verrà scartata dal filtro in create_report
        _photo(filename="foto2.png", content_type="image/png"),
    ]
    validation_case["photos"] = photos
    validation_case["storage_service"].save.side_effect = ["/storage/foto1.jpg", "/storage/foto2.png"]
    return validation_case




@pytest.mark.parametrize(
    "invalid_category_id",
    [
        None,   # Mancante
        "abc",  # Malformata
        999,    # Inesistente
    ]
)
#@pytest.mark.skip(reason="Disabled.")
def test_create_report_raises_error_with_invalid_category(
    report_service_bundle: dict[str, object],
    invalid_category_id: int | str | None,
) -> None:
    service = report_service_bundle["service"]
    reporter = report_service_bundle["reporter"]
    report_repository = report_service_bundle["report_repository"]

    # Simuliamo che il DB non trovi la categoria nel caso si utilizzi il metodo get_by_id
    # con questi parametri accade solo con 999 che non essendo nel database dovrebbe ritornare
    # errore
    report_service_bundle["category_repository"].get_by_id.return_value = None

    with pytest.raises(ValidationError, match="A valid active category is required."):
        service.create_report(
            reporter=reporter,
            category_id=invalid_category_id,
            title="Titolo valido",
            description="Descrizione valida",
            latitude=45.0,
            longitude=9.0,
            photos=[ANY],
        )

    report_repository.add.assert_not_called()


@pytest.mark.parametrize(
    ("invalid_title", "invalid_description"),
    [
        ("", "Descrizione valida"),
        ("Titolo valido", ""),
        (None, "Descrizione valida"),
        ("Titolo valido", None),
        ("", ""),
    ]
)
#@pytest.mark.skip(reason="Disabled.")
def test_create_report_raises_error_when_title_or_description_is_missing(
    validation_case: dict[str, object],
    invalid_title: str | None,
    invalid_description: str | None,
) -> None:
    service = validation_case["service"]
    reporter = validation_case["reporter"]
    report_repository = validation_case["report_repository"]

    with pytest.raises(ValidationError, match="Title and description are required."):
        service.create_report(
            reporter=reporter,
            category_id=5,
            title=invalid_title,
            description=invalid_description,
            latitude=45.0,
            longitude=9.0,
            photos=[ANY],
        )

    report_repository.add.assert_not_called()


@pytest.mark.parametrize(
    ("invalid_lat", "invalid_lon"),
    [
        (None, 9.0),
        (45.0, None),
        (None, None),
        ("stringa", 9.0),
        (45.0, "abc"),
    ]
)
#@pytest.mark.skip(reason="Disabled.")
def test_create_report_raises_error_with_invalid_coordinates(
    validation_case: dict[str, object],
    invalid_lat: float | str | None,
    invalid_lon: float | str | None,
) -> None:
    service = validation_case["service"]
    reporter = validation_case["reporter"]
    report_repository = validation_case["report_repository"]

    with pytest.raises(ValidationError, match=r"Latitude and longitude (are required|must be valid numbers)\."):
        service.create_report(
            reporter=reporter,
            category_id=5,
            title="Titolo",
            description="Descrizione",
            latitude=invalid_lat,
            longitude=invalid_lon,
            photos=[ANY],
        )

    report_repository.add.assert_not_called()


#@pytest.mark.skip(reason="Disabled.")
def test_create_report_raises_error_when_no_valid_photos_are_provided(
    validation_case: dict[str, object],
) -> None:
    service = validation_case["service"]
    reporter = validation_case["reporter"]
    report_repository = validation_case["report_repository"]

    with pytest.raises(ValidationError, match="At least one photo is required."):
        service.create_report(
            reporter=reporter,
            category_id=5,
            title="Titolo",
            description="Descrizione",
            latitude=45.0,
            longitude=9.0,
            # Foto passata senza filename verrà filtrata lasciando la lista vuota
            photos=[_photo(filename=None)], 
        )
    
    report_repository.add.assert_not_called()


#@pytest.mark.skip(reason="Disabled.")
def test_create_report_raises_error_when_too_many_photos_are_provided(
    validation_case: dict[str, object],
) -> None:
    service = validation_case["service"]
    reporter = validation_case["reporter"]
    report_repository = validation_case["report_repository"]

    too_many_photos = [
        _photo(filename="1.jpg"),
        _photo(filename="2.jpg"),
        _photo(filename="3.jpg"),
        _photo(filename="4.jpg"),
    ]

    with pytest.raises(ValidationError, match="A report can contain at most 3 photos."):
        service.create_report(
            reporter=reporter,
            category_id=5,
            title="Titolo",
            description="Descrizione",
            latitude=45.0,
            longitude=9.0,
            photos=too_many_photos,
        )
    
    report_repository.add.assert_not_called()

# Test di successo
#@pytest.mark.skip(reason="Disabled.")
def test_create_report_persists_successfully_with_single_photo(
    valid_single_photo_case: dict[str, object],
) -> None:
    service = valid_single_photo_case["service"]
    session = valid_single_photo_case["session"]
    report_repository = valid_single_photo_case["report_repository"]
    storage_service = valid_single_photo_case["storage_service"]
    reporter = valid_single_photo_case["reporter"]
    photos = valid_single_photo_case["photos"]

    result = service.create_report(
        reporter=reporter,
        category_id=5,
        title="Titolo", 
        description="Descrizione valida.",
        latitude=45.123, 
        longitude=9.456,
        photos=photos,
        is_anonymous=True,
    )

    report_repository.add.assert_called_once_with(ANY)
    session.flush.assert_called_once_with()
    
    storage_service.save.assert_called_once_with(photos[0])
    report_repository.add_photo.assert_called_once_with(ANY)
    
    report_repository.add_status_entry.assert_called_once_with(ANY)
    session.commit.assert_called_once_with()
    
    assert result == "returned_report_instance"


#@pytest.mark.skip(reason="Disabled.")
def test_create_report_filters_invalid_photos_and_processes_multiple_valid_ones(
    valid_multiple_photos_case: dict[str, object],
) -> None:
    service = valid_multiple_photos_case["service"]
    session = valid_multiple_photos_case["session"]
    report_repository = valid_multiple_photos_case["report_repository"]
    storage_service = valid_multiple_photos_case["storage_service"]
    reporter = valid_multiple_photos_case["reporter"]
    photos = valid_multiple_photos_case["photos"]

    result = service.create_report(
        reporter=reporter,
        category_id=5,
        title="Titolo",
        description="Descrizione",
        latitude=45.0,
        longitude=9.0,
        photos=photos, 
    )

    report_repository.add.assert_called_once_with(ANY)
    session.flush.assert_called_once_with()

    # verifica che il salvataggio file sia avvenuto esattamente 2 volte sulle 3 foto totali (la seconda dovrebbe
    # essere scartata perché non ha filename)
    assert storage_service.save.call_count == 2
    storage_service.save.assert_has_calls([
        call(photos[0]), 
        call(photos[2])  
    ])

    assert report_repository.add_photo.call_count == 2
    report_repository.add_photo.assert_has_calls([call(ANY), call(ANY)])

    report_repository.add_status_entry.assert_called_once_with(ANY)
    session.commit.assert_called_once_with()
    
    assert result == "returned_report_instance"