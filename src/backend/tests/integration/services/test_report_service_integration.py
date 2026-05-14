from __future__ import annotations

from io import BytesIO
from unittest.mock import Mock

import pytest
from werkzeug.datastructures import FileStorage

from participium.models.category import Category
from participium.models.enums import ReportStatus, Role
from participium.models.report import ReportStatusHistory
from participium.models.user import User
from participium.repositories.category_repository import CategoryRepository
from participium.repositories.report_repository import ReportRepository
from participium.services.report_service import ReportService

def create_category(db_session):
    category = Category(
        name="Roads",
        is_active=True,
    )

    db_session.add(category)
    db_session.commit()

    return category

def create_citizen(db_session):
    user = User(
        username="citizen",
        first_name="Mario",
        last_name="Rossi",
        email="citizen@example.com",
        password_hash="hashed",
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )

    db_session.add(user)
    db_session.commit()

    return user

def create_operator(db_session, category_id):
    operator = User(
        username="operator",
        first_name="Lucia",
        last_name="Bianchi",
        email="operator@example.com",
        password_hash="hashed",
        role=Role.OPERATOR,
        category_id=category_id,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )

    db_session.add(operator)
    db_session.commit()

    return operator

def create_photo():
    return FileStorage(
        stream=BytesIO(b"fake-image"),
        filename="photo.jpg",
        content_type="image/jpeg",
    )

def create_service(db_session):
    storage_service = Mock()
    storage_service.save.return_value = "uploads/photo.jpg"

    notification_service = Mock()

    return ReportService(
        db_session,
        ReportRepository(db_session),
        CategoryRepository(db_session),
        storage_service,
        notification_service=notification_service,
    )

@pytest.mark.integration
def test_create_report_persists_report_photo_and_status_history(
    db_session,
):
    category = create_category(db_session)

    reporter = create_citizen(db_session)

    service = create_service(db_session)

    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[create_photo()],
    )

    persisted = service.get_report(report.id)

    assert persisted.title == "Broken bench"

    assert persisted.status == ReportStatus.PENDING_APPROVAL

    assert len(persisted.photos) == 1

    assert persisted.photos[0].file_path == "uploads/photo.jpg"

    assert len(persisted.status_history) == 1

    history_entry = persisted.status_history[0]

    assert history_entry.new_status == ReportStatus.PENDING_APPROVAL

@pytest.mark.integration
def test_follow_report_creates_follower_relationship(
    db_session,
):
    category = create_category(db_session)

    reporter = create_citizen(db_session)

    follower = User(
        username="anna",
        first_name="Anna",
        last_name="Verdi",
        email="anna@example.com",
        password_hash="hashed",
        role=Role.CITIZEN,
        is_active=True,
        is_email_verified=True,
        email_notifications_enabled=True,
    )

    db_session.add(follower)
    db_session.commit()

    service = create_service(db_session)

    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[create_photo()],
    )

    report.status = ReportStatus.RESOLVED

    db_session.commit()

    service.follow_report(
        report.id,
        follower,
    )

    db_session.expire_all()

    updated = service.get_report(report.id)

    assert len(updated.followers) == 1

    assert updated.followers[0].user_id == follower.id

@pytest.mark.integration
def test_assign_report_updates_status_and_creates_history(
    db_session,
):
    category = create_category(db_session)

    reporter = create_citizen(db_session)

    operator = create_operator(
        db_session,
        category.id,
    )

    service = create_service(db_session)

    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[create_photo()],
    )

    service.assign_report(
        report.id,
        operator,
        )

    db_session.expire_all()

    updated = service.get_report(report.id)

    history_entries = [
        entry.new_status
        for entry in updated.status_history
    ]

    assert ReportStatus.ASSIGNED in history_entries

@pytest.mark.integration
def test_update_status_persists_new_status(
    db_session,
):
    category = create_category(db_session)

    reporter = create_citizen(db_session)

    operator = create_operator(
        db_session,
        category.id,
    )

    service = create_service(db_session)

    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[create_photo()],
    )

    service.assign_report(
        report.id,
        operator,
    )

    service.update_status(
        report.id,
        operator,
        ReportStatus.IN_PROGRESS.value,
    )

    db_session.expire_all()

    updated = service.get_report(report.id)

    statuses = [
        entry.new_status
        for entry in updated.status_history
    ]

    assert ReportStatus.IN_PROGRESS in statuses