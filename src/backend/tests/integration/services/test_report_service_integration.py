# tests/integration/test_report_service_integration.py
"""
Test di integrazione per ReportService.
 
Usa helpers.py per inserire dati nel DB invece di costruire oggetti inline.
storage_service e notification_service rimangono mock perché sono
infrastruttura esterna (filesystem, email) fuori dal dominio del DB.
"""
from __future__ import annotations
 
from unittest.mock import Mock
 
import pytest
 
from participium.models.enums import ReportStatus
from participium.repositories.category_repository import CategoryRepository
from participium.repositories.report_repository import ReportRepository
from participium.services.report_service import ReportService
from tests.integration.helpers import (
    make_file_storage,
    seed_category,
    seed_user,
)
 
pytestmark = pytest.mark.integration
 
 
# ══════════════════════════════════════════════════════════════════════════════
# Helper locale — costruisce il service con mock per storage e notification
# ══════════════════════════════════════════════════════════════════════════════
 
def _build_service(session) -> ReportService:
    storage = Mock()
    storage.save.return_value = "uploads/photo.jpg"
    notification = Mock()
    return ReportService(
        session,
        ReportRepository(session),
        CategoryRepository(session),
        storage,
        notification_service=notification,
    )
 
 
# ══════════════════════════════════════════════════════════════════════════════
# create_report
# ══════════════════════════════════════════════════════════════════════════════
 
def test_create_report_persists_report_photo_and_status_history(session):
    category = seed_category(session, name="Roads")
    reporter = seed_user(session, username="citizen", email="citizen@test.com")
    session.commit()
 
    service = _build_service(session)
    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[make_file_storage()],
    )
 
    persisted = service.get_report(report.id)
 
    assert persisted.title == "Broken bench"
    assert persisted.status == ReportStatus.PENDING_APPROVAL
    assert len(persisted.photos) == 1
    assert persisted.photos[0].file_path == "uploads/photo.jpg"
    assert len(persisted.status_history) == 1
    assert persisted.status_history[0].new_status == ReportStatus.PENDING_APPROVAL
 
 
# ══════════════════════════════════════════════════════════════════════════════
# follow_report
# ══════════════════════════════════════════════════════════════════════════════
 
def test_follow_report_creates_follower_relationship(session):
    category = seed_category(session)
    reporter = seed_user(session, username="reporter", email="reporter@test.com")
    follower = seed_user(session, username="follower", email="follower@test.com")
    session.commit()
 
    service = _build_service(session)
    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[make_file_storage()],
    )
 
    # Il report deve essere pubblico per poter essere seguito
    report.status = ReportStatus.RESOLVED
    session.commit()
 
    service.follow_report(report.id, follower)
    session.expire_all()
 
    updated = service.get_report(report.id)
    assert len(updated.followers) == 1
    assert updated.followers[0].user_id == follower.id
 
 
# ══════════════════════════════════════════════════════════════════════════════
# assign_report
# ══════════════════════════════════════════════════════════════════════════════
 
def test_assign_report_updates_status_and_creates_history(session):
    category = seed_category(session)
    reporter = seed_user(session, username="citizen", email="citizen@test.com")
    operator = seed_user(
        session, username="operator", email="operator@test.com",
        role=__import__("participium.models.enums", fromlist=["Role"]).Role.OPERATOR,
        category_id=category.id,
    )
    session.commit()
 
    service = _build_service(session)
    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[make_file_storage()],
    )
 
    service.assign_report(report.id, operator)
    session.expire_all()
 
    updated = service.get_report(report.id)
    statuses = [e.new_status for e in updated.status_history]
    assert ReportStatus.ASSIGNED in statuses
 
 
# ══════════════════════════════════════════════════════════════════════════════
# update_status
# ══════════════════════════════════════════════════════════════════════════════
 
def test_update_status_persists_new_status(session):
    from participium.models.enums import Role
 
    category = seed_category(session)
    reporter = seed_user(session, username="citizen", email="citizen@test.com")
    operator = seed_user(
        session, username="operator", email="operator@test.com",
        role=Role.OPERATOR, category_id=category.id,
    )
    session.commit()
 
    service = _build_service(session)
    report = service.create_report(
        reporter=reporter,
        category_id=category.id,
        title="Broken bench",
        description="Bench destroyed",
        latitude=45.0,
        longitude=7.0,
        photos=[make_file_storage()],
    )
 
    service.assign_report(report.id, operator)
    service.update_status(report.id, operator, ReportStatus.IN_PROGRESS.value)
    session.expire_all()
 
    updated = service.get_report(report.id)
    statuses = [e.new_status for e in updated.status_history]
    assert ReportStatus.IN_PROGRESS in statuses