from __future__ import annotations
from unittest.mock import Mock
import pytest

from participium.services.report_service import ReportService
from participium.core.exceptions import ValidationError
from participium.models.user import User
from participium.models.report import Report
from participium.models.category import Category
from werkzeug.datastructures import FileStorage

VALID_REPORTER = User(id=1, username="reporter.test")
VALID_CATEGORY = Category(id=1, is_active=True)
INACTIVE_CATEGORY = Category(id=2, is_active=False)
VALID_PHOTO = FileStorage(filename="image.jpg")
INVALID_PHOTO = FileStorage(filename=None)
INVALID_SET_PHOTO_NO_FILENAME = [INVALID_PHOTO]
INVALID_SET_PHOTO_TOO_MANY = [VALID_PHOTO, VALID_PHOTO, VALID_PHOTO, VALID_PHOTO]

@pytest.fixture
def report_service():

    mock_session = Mock()
    mock_rep_repo = Mock()
    mock_cat_repo = Mock()
    mock_storage = Mock()

    def mock_get_cat(cat_id):
        if cat_id == 1: return VALID_CATEGORY
        if cat_id == 2: return INACTIVE_CATEGORY
        return None
    mock_cat_repo.get_by_id = mock_get_cat

    service = ReportService(
        session=mock_session,
        report_repository=mock_rep_repo,
        category_repository=mock_cat_repo,
        storage_service=mock_storage
    )

    service.get_report = Mock(return_value=Report(id=1, title="Titolo"))

    return service

@pytest.mark.parametrize("reporter, category_id, title, description, latitude, longitude, photos, is_anonymous, expected", [
    (VALID_REPORTER, 1, "Title", "description", 1.0, 1.0, [VALID_PHOTO], True, Report),        # Successo
    (VALID_REPORTER, None, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, "abc", "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, 999, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, 2, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError), # Inattiva (ID 2)
    (VALID_REPORTER, 1, None, "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, 1, "Title", None, 1.0, 1.0, [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, 1, "Title", "Description", None, 1.0, [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, 1, "Title", "Description", 1.0, "abc", [VALID_PHOTO], True, ValidationError),
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, [], True, ValidationError),
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, INVALID_SET_PHOTO_NO_FILENAME, True, ValidationError),
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, INVALID_SET_PHOTO_TOO_MANY, True, ValidationError),
])
def test_create_report(report_service, reporter, category_id, title, description, latitude, longitude, photos, is_anonymous, expected):
    if expected == ValidationError:
        with pytest.raises(ValidationError):
            report_service.create_report(
                reporter, category_id, title, description, 
                latitude, longitude, photos, is_anonymous
            )
    else:
        result = report_service.create_report(
            reporter, category_id, title, description, 
            latitude, longitude, photos, is_anonymous
        )
        assert isinstance(result, Report)
