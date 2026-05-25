from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from participium.models.enums import ReportStatus, Role
from participium.models.report import (
    Report,
    ReportFollower,
    ReportPhoto,
    ReportStatusHistory,
)
from participium.repositories.report_repository import ReportRepository
from tests.integration.helpers import seed_category, seed_photo, seed_report, seed_user

pytestmark = pytest.mark.integration


def test_add_and_get_by_id(session):
    repo = ReportRepository(session)

    report = Report(
        title="Buca in strada",
        description="Pericolo",
        latitude=45.0,
        longitude=9.0,
        category_id=1,
        reporter_id=1,
        status=ReportStatus.PENDING_APPROVAL,
    )
    result = repo.add(report)
    session.commit()

    assert result.id is not None
    fetched = repo.get_by_id(result.id)
    assert fetched is not None
    assert fetched.title == "Buca in strada"


def test_get_by_id_nonexistent_returns_none(session):
    repo = ReportRepository(session)
    assert repo.get_by_id(99999) is None


def test_manage_related_entities(session):
    repo = ReportRepository(session)

    report = Report(
        title="T", description="D", latitude=0.0, longitude=0.0, category_id=1
    )
    session.add(report)
    session.commit()

    photo = ReportPhoto(
        report_id=report.id, file_path="/path/img.png", original_filename="img.png"
    )
    repo.add_photo(photo)

    history = ReportStatusHistory(
        report_id=report.id, new_status=ReportStatus.ASSIGNED
    )
    repo.add_status_entry(history)

    follower = ReportFollower(report_id=report.id, user_id=10)
    repo.add_follower(follower)
    session.commit()

    assert repo.get_follower(report.id, 10) is not None
    assert len(repo.list_followers(report.id)) == 1

    repo.remove_follower(repo.get_follower(report.id, 10))
    session.commit()
    assert repo.get_follower(report.id, 10) is None


def test_list_reports_filter_by_category(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Cat1",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.add(
        Report(
            title="Cat2",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=2,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.commit()

    results = repo.list_reports(category_id=1)
    assert len(results) == 1
    assert results[0].title == "Cat1"


def test_list_reports_filter_by_status(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Assigned",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.add(
        Report(
            title="Pending",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.commit()

    results = repo.list_reports(status=ReportStatus.ASSIGNED)
    assert all(r.status == ReportStatus.ASSIGNED for r in results)


def test_list_reports_public_only(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Public",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.add(
        Report(
            title="Private",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.commit()

    results = repo.list_reports(public_only=True)
    titles = [r.title for r in results]
    assert "Public" in titles
    assert "Private" not in titles


def test_list_reports_filter_by_date_from(session):
    repo = ReportRepository(session)
    base = datetime.utcnow()

    session.add(
        Report(
            title="Old",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base - timedelta(days=2),
        )
    )
    session.add(
        Report(
            title="New",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base,
        )
    )
    session.commit()

    results = repo.list_reports(date_from=base - timedelta(days=1))
    titles = [r.title for r in results]
    assert "New" in titles
    assert "Old" not in titles


def test_list_reports_filter_by_date_to(session):
    repo = ReportRepository(session)
    base = datetime.utcnow()

    session.add(
        Report(
            title="Old",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base - timedelta(days=2),
        )
    )
    session.add(
        Report(
            title="New",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base,
        )
    )
    session.commit()

    results = repo.list_reports(date_to=base - timedelta(days=1))
    titles = [r.title for r in results]
    assert "Old" in titles
    assert "New" not in titles


def test_list_reports_without_date_filters(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="R",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.commit()

    results = repo.list_reports(date_from=None, date_to=None)
    assert len(results) >= 1


def test_list_reports_sort_asc(session):
    repo = ReportRepository(session)
    base = datetime.utcnow()

    session.add(
        Report(
            title="Vecchio",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base - timedelta(days=1),
        )
    )
    session.add(
        Report(
            title="Nuovo",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base + timedelta(days=1),
        )
    )
    session.commit()

    results = repo.list_reports(sort="asc")
    titles = [r.title for r in results]
    assert titles.index("Vecchio") < titles.index("Nuovo")


def test_list_reports_sort_desc(session):
    repo = ReportRepository(session)
    base = datetime.utcnow()

    session.add(
        Report(
            title="Vecchio",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base - timedelta(days=1),
        )
    )
    session.add(
        Report(
            title="Nuovo",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
            created_at=base + timedelta(days=1),
        )
    )
    session.commit()

    results = repo.list_reports(sort="desc")
    titles = [r.title for r in results]
    assert titles.index("Nuovo") < titles.index("Vecchio")


def test_list_pending_without_filters(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="P1",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.add(
        Report(
            title="P2",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=2,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.commit()

    results = repo.list_pending(category_id=None, date_from=None, date_to=None)
    assert len(results) == 2


def test_list_pending_filter_by_category(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Cat1",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.add(
        Report(
            title="Cat2",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=2,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.commit()

    results = repo.list_pending(category_id=1)
    assert len(results) == 1
    assert results[0].title == "Cat1"


def test_list_pending_filter_by_date_from(session):
    repo = ReportRepository(session)
    base = datetime.utcnow()

    session.add(
        Report(
            title="Old",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
            created_at=base - timedelta(days=2),
        )
    )
    session.add(
        Report(
            title="New",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
            created_at=base,
        )
    )
    session.commit()

    results = repo.list_pending(date_from=base - timedelta(days=1))
    titles = [r.title for r in results]
    assert "New" in titles
    assert "Old" not in titles


def test_list_pending_filter_by_date_to(session):
    repo = ReportRepository(session)
    base = datetime.utcnow()

    session.add(
        Report(
            title="Old",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
            created_at=base - timedelta(days=2),
        )
    )
    session.add(
        Report(
            title="New",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
            created_at=base,
        )
    )
    session.commit()

    results = repo.list_pending(date_to=base - timedelta(days=1))
    titles = [r.title for r in results]
    assert "Old" in titles
    assert "New" not in titles


def test_list_user_reports(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Mine",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            reporter_id=5,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.add(
        Report(
            title="Other",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            reporter_id=6,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.commit()

    results = repo.list_user_reports(user_id=5)
    assert len(results) == 1
    assert results[0].title == "Mine"


def test_list_for_category_excludes_pending(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Pending",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=10,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.add(
        Report(
            title="Assigned",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=10,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.commit()

    results = repo.list_for_category(category_id=10)
    titles = [r.title for r in results]
    assert "Assigned" in titles
    assert "Pending" not in titles


def test_list_operator_reports_by_role(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="Cat10",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=10,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.add(
        Report(
            title="Cat20",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=20,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.commit()

    op_results = repo.list_operator_reports(role=Role.OPERATOR, category_id=10)
    assert all(r.category_id == 10 for r in op_results)

    admin_results = repo.list_operator_reports(role=Role.ADMIN, category_id=None)
    assert len(admin_results) >= 2


def test_list_all(session):
    repo = ReportRepository(session)
    session.add(
        Report(
            title="R1",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.PENDING_APPROVAL,
        )
    )
    session.add(
        Report(
            title="R2",
            description="D",
            latitude=0.0,
            longitude=0.0,
            category_id=1,
            status=ReportStatus.ASSIGNED,
        )
    )
    session.commit()

    results = repo.list_all()
    assert len(results) == 2