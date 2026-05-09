from __future__ import annotations

import pytest

from werkzeug.datastructures import FileStorage

from participium.core.exceptions import ValidationError
from participium.models.category import Category
from participium.models.enums import ReportStatus, Role
from participium.models.report import Report
from participium.models.user import User
from participium.services.report_service import ReportService



# Fake Infrastructure

class FakeSession:

    def commit(self):
        pass

    def flush(self):
        pass


class FakeStorageService:

    def save(self, file):
        return "fake_path/image.jpg"


class FakeCategoryRepository:

    def get_by_id(self, category_id):

        if category_id == 1:

            return Category(
                id=1,
                name="Roads",
                is_active=True,
            )

        if category_id == 2:

            return Category(
                id=2,
                name="Lighting",
                is_active=False,
            )

        return None


class FakeReportRepository:

    def __init__(self):

        self.reports = {}
        self.photos = []
        self.status_entries = []
        self.next_id = 1

    def add(self, report):

        if getattr(report, "id", None) is None:
            report.id = self.next_id
            self.next_id += 1

        self.reports[report.id] = report

    def add_photo(self, photo):

        self.photos.append(photo)

    def add_status_entry(self, entry):

        self.status_entries.append(entry)

    def get_by_id(self, report_id):

        return self.reports.get(report_id)



# Fixtures Data

VALID_REPORTER = User(
    id=1,
    username="citizen",
    first_name="Mario",
    last_name="Rossi",
    email="citizen@test.com",
    password_hash="hash",
    role=Role.CITIZEN,
    is_active=True,
    is_email_verified=True,
)

VALID_PHOTO = FileStorage(
    filename="image.jpg",
    content_type="image/jpeg",
)

INVALID_PHOTO = FileStorage(
    filename=None,
)

INVALID_SET_PHOTO_NO_FILENAME = [
    INVALID_PHOTO,
]

INVALID_SET_PHOTO_TOO_MANY = [
    VALID_PHOTO,
    VALID_PHOTO,
    VALID_PHOTO,
    VALID_PHOTO,
]



# Fixture

@pytest.fixture
def report_service():

    repo = FakeReportRepository()

    return ReportService(
        session=FakeSession(),
        report_repository=repo,
        category_repository=FakeCategoryRepository(),
        storage_service=FakeStorageService(),
    )



# Equivalence Class Tests

@pytest.mark.parametrize(
    "category_id, title, description, latitude, longitude, photos, expected",
    [

        # TC4-01
        (
            1,
            "Title",
            "Description",
            1.0,
            1.0,
            [VALID_PHOTO],
            Report,
        ),

        # TC4-02
        (
            None,
            "Title",
            "Description",
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-03
        (
            "abc",
            "Title",
            "Description",
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-04
        (
            999,
            "Title",
            "Description",
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-05
        (
            2,
            "Title",
            "Description",
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-06
        (
            1,
            None,
            "Description",
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-07
        (
            1,
            "Title",
            None,
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-08
        (
            1,
            None,
            None,
            1.0,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-09
        (
            1,
            "Title",
            "Description",
            None,
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-10
        (
            1,
            "Title",
            "Description",
            1.0,
            None,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-11
        (
            1,
            "Title",
            "Description",
            "abc",
            1.0,
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-12
        (
            1,
            "Title",
            "Description",
            1.0,
            "abc",
            [VALID_PHOTO],
            ValidationError,
        ),

        # TC4-13
        (
            1,
            "Title",
            "Description",
            1.0,
            1.0,
            [],
            ValidationError,
        ),

        # TC4-14
        (
            1,
            "Title",
            "Description",
            1.0,
            1.0,
            INVALID_SET_PHOTO_NO_FILENAME,
            ValidationError,
        ),

        # TC4-15
        (
            1,
            "Title",
            "Description",
            1.0,
            1.0,
            INVALID_SET_PHOTO_TOO_MANY,
            ValidationError,
        ),
    ],
)

def test_create_report(
    report_service,
    category_id,
    title,
    description,
    latitude,
    longitude,
    photos,
    expected,
):

    if expected == ValidationError:

        with pytest.raises(ValidationError):

            report_service.create_report(
                reporter=VALID_REPORTER,
                category_id=category_id,
                title=title,
                description=description,
                latitude=latitude,
                longitude=longitude,
                photos=photos,
                is_anonymous=True,
            )

    else:

        result = report_service.create_report(
            reporter=VALID_REPORTER,
            category_id=category_id,
            title=title,
            description=description,
            latitude=latitude,
            longitude=longitude,
            photos=photos,
            is_anonymous=True,
        )

        assert isinstance(result, Report)

        assert result.status == ReportStatus.PENDING_APPROVAL

        assert result.reporter_id == VALID_REPORTER.id