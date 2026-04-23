from __future__ import annotations

import pytest

from participium.services.report_service import ReportService
from participium.core.exceptions import ValidationError
from participium.models.user import User
from participium.models.report import Report
from participium.models.report import ReportPhoto
from participium.models.category import Category
from werkzeug.datastructures import FileStorage



VALID_REPORTER = User(
    id=1,
    username="reporter.test",
)

INACTIVE_CATEGORY = Category(
    id = 1,
    is_active = False,
)


VALID_PHOTO = FileStorage(
    filename = "image.jpg",
)

INVALID_PHOTO = FileStorage(
    filename = None,
)

INVALID_SET_PHOTO_NO_FILENAME = [INVALID_PHOTO]
INVALID_SET_PHOTO_TOO_MANY = [VALID_PHOTO, VALID_PHOTO, VALID_PHOTO, VALID_PHOTO]



@pytest.fixture
def seed_report_data() -> None:
    pass


@pytest.mark.parametrize("reporter, category_id, title, description, latitude, longitude, photos, is_anonymous, expected", [
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, Report),    # Success
    (VALID_REPORTER, None, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Missing category_id
    (VALID_REPORTER, "1", "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Malformed category_id
    (VALID_REPORTER, 999, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Unknown category_id
    (VALID_REPORTER, INACTIVE_CATEGORY.id, "Title", "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Inactive category_id
    (VALID_REPORTER, 1, None, "Description", 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Missing title
    (VALID_REPORTER, 1, "Title", None, 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Missing description
    (VALID_REPORTER, 1, None, None, 1.0, 1.0, [VALID_PHOTO], True, ValidationError),    # Missing title and description
    (VALID_REPORTER, 1, "Title", "Description", None, 1.0, [VALID_PHOTO], True, ValidationError),    # Missing latitude
    (VALID_REPORTER, 1, "Title", "Description", 1.0, None, [VALID_PHOTO], True, ValidationError),    # Missing longitude
    (VALID_REPORTER, 1, "Title", "Description", None, None, [VALID_PHOTO], True, ValidationError),    # Missing latitude and longitude
    (VALID_REPORTER, 1, "Title", "Description", "abc", 1.0, [VALID_PHOTO], True, ValidationError),    # Coordinates cannot be converted to valid numeric value
    (VALID_REPORTER, 1, "Title", "Description", 1.0, "abc", [VALID_PHOTO], True, ValidationError),    # Coordinates cannot be converted to valid numeric value
    (VALID_REPORTER, 1, "Title", "Description", "abc", "abc", [VALID_PHOTO], True, ValidationError),    # Coordinates cannot be converted to valid numeric value
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, [], True, ValidationError),    # No valid photos
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, INVALID_SET_PHOTO_NO_FILENAME, True, ValidationError),    # Invalid photo
    (VALID_REPORTER, 1, "Title", "Description", 1.0, 1.0, INVALID_SET_PHOTO_TOO_MANY, True, ValidationError),    # Too many photo
])
def test_create_report(reporter, category_id, title, description, latitude, longitude, photos, is_anonymous, expected) -> Report:
    if expected == ValidationError:
        with pytest.raises(ValidationError):
            ReportService.create_report(
                reporter, category_id, title, description, 
                latitude, longitude, photos, is_anonymous
            )
    else:
        result = ReportService.create_report(
            reporter, category_id, title, description, 
            latitude, longitude, photos, is_anonymous
        )
        assert isinstance(result, Report)
